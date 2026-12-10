using Microsoft.Extensions.DependencyInjection;
using ScopeLab;

static void Require(bool condition, string reason) {
    if (!condition) throw new Exception(reason);
}
static TaskCompletionSource<T> Gate<T>() => new(TaskCreationOptions.RunContinuationsAsynchronously);
static async Task Reject<T>(Func<Task> action, string? message = null) where T : Exception {
    try { await action(); }
    catch (T e) {
        if (message is not null) Require(e.Message == message, "unexpected failure reason");
        return;
    }
    throw new Exception("expected " + typeof(T).Name);
}
var services = new ServiceCollection();
services.AddSingleton<ScopeLedger>();
services.AddScoped<ScopeResource>();
services.AddScoped<SyntheticJob>();
services.AddSingleton<WorkScopeRunner>();
await using var provider = services.BuildServiceProvider(new ServiceProviderOptions {
    ValidateOnBuild = true, ValidateScopes = true
});
var ledger = provider.GetRequiredService<ScopeLedger>();
var runner = provider.GetRequiredService<WorkScopeRunner>();
void Closed(Guid id) {
    Require(ledger.Opened.TryGetValue(id, out var opens) && opens == 1, "scope opening");
    Require(ledger.Closed.TryGetValue(id, out var closes) && closes == 1, "async close once");
}
var a = await runner.ExecuteAsync(new("registration", "A"));
Require(a.Kind == "registration" && a.Key == "A", "receipt identity");
Closed(a.ScopeId);
Console.WriteLine("PASS normal disposal before return");

var failed = Gate<Guid>();
await Reject<InvalidOperationException>(() => runner.ExecuteAsync(
    new("registration", "B", JobMode.Fault), entered: failed), "synthetic work fault");
var failedId = await failed.Task.WaitAsync(TimeSpan.FromSeconds(5));
Closed(failedId);
Require(a.ScopeId != failedId, "fault reused previous scope");
Console.WriteLine("PASS exception disposes exact scope");

using (var before = new CancellationTokenSource()) {
    before.Cancel();
    int count = ledger.Opened.Count;
    await Reject<OperationCanceledException>(() => runner.ExecuteAsync(new("registration", "C"), before.Token));
    Require(count == ledger.Opened.Count, "pre-cancel allocated resource");
}
Console.WriteLine("PASS pre-cancel allocates no scope");

using (var during = new CancellationTokenSource()) {
    var entered = Gate<Guid>();
    var release = Gate<bool>();
    var work = runner.ExecuteAsync(new("registration", "D", JobMode.Wait),
        during.Token, entered, release.Task);
    var id = await entered.Task.WaitAsync(TimeSpan.FromSeconds(5));
    Require(!ledger.Closed.ContainsKey(id), "premature disposal");
    during.Cancel();
    await Reject<OperationCanceledException>(() => work.WaitAsync(TimeSpan.FromSeconds(5)));
    Closed(id);
}
Console.WriteLine("PASS in-flight cancellation closes scope");

var e = Gate<Guid>(); var f = Gate<Guid>(); var unblock = Gate<bool>();
var one = runner.ExecuteAsync(new("registration", "E", JobMode.Wait), entered: e, release: unblock.Task);
var two = runner.ExecuteAsync(new("report-export", "E", JobMode.Wait), entered: f, release: unblock.Task);
var firstId = await e.Task.WaitAsync(TimeSpan.FromSeconds(5));
var secondId = await f.Task.WaitAsync(TimeSpan.FromSeconds(5));
Require(firstId != secondId, "concurrent scopes shared");
Require(!ledger.Closed.ContainsKey(firstId) && !ledger.Closed.ContainsKey(secondId), "closed in flight");
unblock.SetResult(true);
var receipts = await Task.WhenAll(one, two).WaitAsync(TimeSpan.FromSeconds(5));
Require(receipts[0] == new Receipt("registration", "E", firstId), "first receipt");
Require(receipts[1] == new Receipt("report-export", "E", secondId), "transfer receipt");
Closed(firstId); Closed(secondId);
Console.WriteLine("PASS parallel isolation and report-export transfer");

var next = await runner.ExecuteAsync(new("booking", "F"));
Closed(next.ScopeId);
Require(next.Kind == "booking" && next.Key == "F", "next work receipt");
Require(ledger.Opened.Count == 6 && ledger.Closed.Count == 6, "unexpected scope count");
Require(ledger.Opened.Keys.All(id => ledger.Closed.TryGetValue(id, out var count) && count == 1),
    "resource leak or double-dispose");
Console.WriteLine("PASS recovery and complete disposal ledger");
