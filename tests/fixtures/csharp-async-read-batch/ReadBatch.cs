namespace AsyncReadLab;

// Small, known, independent READ operations only. No shared DbContext, writes,
// fire-and-forget, or implicit rollback. Callers own the individual operations.
public static class ReadBatch {
    public const int MaxReads = 8;

    public static Task<T[]> ReadAllAsync<T>(
        IReadOnlyList<Func<CancellationToken, Task<T>>> reads,
        CancellationToken cancellationToken = default) {
        ArgumentNullException.ThrowIfNull(reads);
        var snapshot = reads.ToArray();
        if (snapshot.Length > MaxReads || snapshot.Any(read => read is null))
            throw new ArgumentException("Invalid read batch", nameof(reads));
        if (cancellationToken.IsCancellationRequested)
            return Task.FromCanceled<T[]>(cancellationToken);

        // Return WhenAll itself so Task.Exception retains every child fault.
        // InvokeAsync turns a synchronous delegate throw into a faulted task,
        // so it cannot abandon other already-started reads.
        return Task.WhenAll(snapshot.Select(read => InvokeAsync(read, cancellationToken)).ToArray());
    }

    private static async Task<T> InvokeAsync<T>(
        Func<CancellationToken, Task<T>> read, CancellationToken token) {
        token.ThrowIfCancellationRequested();
        return await read(token).ConfigureAwait(false);
    }
}
