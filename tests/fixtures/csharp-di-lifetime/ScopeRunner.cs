using System.Collections.Concurrent;
using Microsoft.Extensions.DependencyInjection;

namespace ScopeLab;

public enum JobMode { Normal, Fault, Wait }
public sealed record WorkItem(string Kind, string Key, JobMode Mode = JobMode.Normal);
public sealed record Receipt(string Kind, string Key, Guid ScopeId);

// Synthetic observable resource, not a production database or notification transport.
public sealed class ScopeLedger {
    public ConcurrentDictionary<Guid, int> Opened { get; } = new();
    public ConcurrentDictionary<Guid, int> Closed { get; } = new();
}

public sealed class ScopeResource : IAsyncDisposable {
    private readonly ScopeLedger ledger;
    public Guid Id { get; } = Guid.NewGuid();
    public bool IsDisposed { get; private set; }
    public ScopeResource(ScopeLedger ledger) {
        this.ledger = ledger;
        if (!ledger.Opened.TryAdd(Id, 1)) throw new InvalidOperationException("duplicate scope");
    }
    public async ValueTask DisposeAsync() {
        await Task.Yield(); // the owner must await async disposal
        IsDisposed = true;
        ledger.Closed.AddOrUpdate(Id, 1, (_, n) => n + 1);
    }
}

public sealed class SyntheticJob(ScopeResource resource) {
    public async Task<Receipt> RunAsync(WorkItem work, TaskCompletionSource<Guid>? entered,
        Task? release, CancellationToken cancellationToken) {
        if (resource.IsDisposed) throw new ObjectDisposedException(nameof(ScopeResource));
        entered?.TrySetResult(resource.Id);
        if (work.Mode == JobMode.Fault) throw new InvalidOperationException("synthetic work fault");
        if (work.Mode == JobMode.Wait) {
            if (release is null) throw new ArgumentException("missing release gate");
            await release.WaitAsync(cancellationToken);
        }
        cancellationToken.ThrowIfCancellationRequested();
        if (resource.IsDisposed) throw new ObjectDisposedException(nameof(ScopeResource));
        return new Receipt(work.Kind, work.Key, resource.Id);
    }
}

// Long-lived worker owns a fresh asynchronous scope per work item, never captures a scoped service.
public sealed class WorkScopeRunner(IServiceScopeFactory scopes) {
    public async Task<Receipt> ExecuteAsync(WorkItem work, CancellationToken cancellationToken = default,
        TaskCompletionSource<Guid>? entered = null, Task? release = null) {
        cancellationToken.ThrowIfCancellationRequested();
        await using var scope = scopes.CreateAsyncScope();
        var job = scope.ServiceProvider.GetRequiredService<SyntheticJob>();
        return await job.RunAsync(work, entered, release, cancellationToken);
    }
}
