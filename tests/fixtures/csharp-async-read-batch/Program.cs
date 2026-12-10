using AsyncReadLab;
using System.Threading;

static void Require(bool condition, string message) {
    if (!condition) throw new Exception(message);
}
static TaskCompletionSource<string> Gate() => new(TaskCreationOptions.RunContinuationsAsynchronously);
static async Task Reject<TException>(Task action) where TException : Exception {
    try { await action.WaitAsync(TimeSpan.FromSeconds(5)); }
    catch (TException) { return; }
    throw new Exception("Expected " + typeof(TException).Name);
}
static void Invalid(Action action) {
    try { action(); }
    catch (ArgumentException) { return; }
    throw new Exception("Expected invalid batch");
}
var first = Gate();
var second = Gate();
var calls = 0;
var ordered = ReadBatch.ReadAllAsync<string>([
    _ => { calls++; return first.Task; },
    _ => { calls++; return second.Task; }
]);
Require(calls == 2 && !ordered.IsCompleted, "both independent reads started");
second.SetResult("eligibility");
Require(!ordered.IsCompleted, "no premature or partial result");
first.SetResult("registration");
Require((await ordered.WaitAsync(TimeSpan.FromSeconds(5))).SequenceEqual(
    new[] { "registration", "eligibility" }), "input order retained");
Console.WriteLine("PASS ordered result after all reads");

var sibling = Gate();
var fault = ReadBatch.ReadAllAsync<string>([
    _ => throw new InvalidOperationException("sync fault"),
    _ => sibling.Task
]);
Require(!fault.IsCompleted, "synchronous throw abandoned sibling");
sibling.SetException(new ArgumentException("late fault"));
await Reject<Exception>(fault);
Require(fault.IsFaulted && fault.Exception!.InnerExceptions.Select(e => e.Message)
    .OrderBy(x => x, StringComparer.Ordinal).SequenceEqual(new[] { "late fault", "sync fault" }),
    "both failures observable");
Console.WriteLine("PASS synchronous and asynchronous faults observed");

using (var cts = new CancellationTokenSource()) {
    var survivor = Gate();
    var canceled = ReadBatch.ReadAllAsync<string>([
        async token => { await Task.Delay(Timeout.Infinite, token); return "never"; },
        _ => survivor.Task
    ], cts.Token);
    cts.Cancel();
    Require(!canceled.IsCompleted, "cancellation incorrectly declared whole batch finished");
    survivor.SetResult("done");
    await Reject<OperationCanceledException>(canceled);
    Require(canceled.IsCanceled, "cancellation status");
}
Console.WriteLine("PASS cooperative cancellation waits for remaining work");

using (var cts = new CancellationTokenSource()) {
    var failing = Gate();
    var mixed = ReadBatch.ReadAllAsync<string>([
        async token => { await Task.Delay(Timeout.Infinite, token); return "never"; },
        _ => failing.Task
    ], cts.Token);
    cts.Cancel();
    failing.SetException(new InvalidOperationException("actual fault"));
    await Reject<InvalidOperationException>(mixed);
    Require(mixed.IsFaulted && mixed.Exception!.InnerExceptions.Single().Message == "actual fault",
        "fault not hidden by cancellation");
}
Console.WriteLine("PASS fault takes precedence over cancellation");

using (var cts = new CancellationTokenSource()) {
    cts.Cancel();
    int started = 0;
    var pre = ReadBatch.ReadAllAsync<string>([
        _ => { started++; return Task.FromResult("unexpected"); }
    ], cts.Token);
    await Reject<OperationCanceledException>(pre);
    Require(started == 0 && pre.IsCanceled, "pre-cancel started work");
}
int invalidStarted = 0;
Func<CancellationToken, Task<string>> read = _ => {
    invalidStarted++; return Task.FromResult("unexpected");
};
Invalid(() => { _ = ReadBatch.ReadAllAsync<string>([read, null!]); });
Invalid(() => { _ = ReadBatch.ReadAllAsync(Enumerable.Repeat(read, ReadBatch.MaxReads + 1).ToArray()); });
Require(invalidStarted == 0, "invalid batch started partial work");
Require((await ReadBatch.ReadAllAsync<string>([])).Length == 0, "empty result");
Console.WriteLine("PASS pre-cancel invalid and empty boundary");

var report = await ReadBatch.ReadAllAsync<int>([
    _ => Task.FromResult(3), _ => Task.FromResult(7)
]);
Require(report.SequenceEqual(new[] { 3, 7 }) && report.Sum() == 10, "report transfer/recovery");
Console.WriteLine("PASS independent report read transfer and recovery");
