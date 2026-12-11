using GenericKeyIndexLab;

static void Check(bool condition)
{
    if (!condition) throw new InvalidOperationException("Assertion failed");
}
static void Reject<T>(Action action, string parameter) where T : ArgumentException
{
    try { action(); }
    catch (T e) when (e.ParamName == parameter) { return; }
    throw new InvalidOperationException("Expected rejection: " + parameter);
}
static KeyValuePair<K,V> Entry<K,V>(K key,V value) => new(key,value);
static bool ValidCode(string s) => !string.IsNullOrWhiteSpace(s);
var source = new List<KeyValuePair<string,int>> { Entry("S01",0), Entry("S02",12) };
var index = new UniqueKeyIndex<string,int>(source,StringComparer.Ordinal,ValidCode);
Check(index.Count == 2 && index.TryGet("S01",out var zero) && zero == 0);
Check(!index.TryGet("missing",out var absent) && absent == 0);
Console.WriteLine("PASS missing versus stored default");
Reject<ArgumentException>(() => new UniqueKeyIndex<string,int>(
    new[] { Entry("S01",1),Entry("S01",2) },StringComparer.Ordinal,ValidCode),"source");
Check(index.TryGet("S01",out zero) && zero == 0);
Console.WriteLine("PASS duplicate key rejects whole construction");
var caseSensitive = new UniqueKeyIndex<string,int>(
    new[] { Entry("A",1),Entry("a",2) },StringComparer.Ordinal,ValidCode);
Check(caseSensitive.Count == 2 && caseSensitive.TryGet("a",out var lower) && lower == 2);
Reject<ArgumentException>(() => new UniqueKeyIndex<string,int>(
    new[] { Entry("A",1),Entry("a",2) },StringComparer.OrdinalIgnoreCase,ValidCode),"source");
var ignoreCase = new UniqueKeyIndex<string,int>(new[] { Entry("A",3) },StringComparer.OrdinalIgnoreCase,ValidCode);
Check(ignoreCase.TryGet("a",out var three) && three == 3);
Console.WriteLine("PASS comparer defines identity consistently");
Reject<ArgumentNullException>(() => index.TryGet(null!,out _),"key");
Reject<ArgumentException>(() => index.TryGet(" ",out _),"key");
Reject<ArgumentException>(() => new UniqueKeyIndex<string,int>(new[] { Entry("",1) },StringComparer.Ordinal,ValidCode),"key");
Reject<ArgumentNullException>(() => new UniqueKeyIndex<string,int>(source,null!,ValidCode),"comparer");
Reject<ArgumentNullException>(() => new UniqueKeyIndex<string,int>(null!,StringComparer.Ordinal,ValidCode),"source");
Reject<ArgumentNullException>(() => new UniqueKeyIndex<string,int>(source,StringComparer.Ordinal,null!),"validKey");
Console.WriteLine("PASS invalid input rejects at both boundaries");
source.Clear();
Check(index.Count == 2 && index.TryGet("S02",out var twelve) && twelve == 12);
var empty = new UniqueKeyIndex<int,string>(Array.Empty<KeyValuePair<int,string>>(),EqualityComparer<int>.Default,k => k > 0);
Check(empty.Count == 0 && !empty.TryGet(1,out _));
Console.WriteLine("PASS snapshot associations and empty input");
var scores = new UniqueKeyIndex<int,string?>(new[] { Entry<int,string?>(42,null),Entry<int,string?>(43,"ready") },EqualityComparer<int>.Default,k => k > 0);
Check(scores.TryGet(42,out var missingScore) && missingScore is null);
Check(!scores.TryGet(44,out var noRecord) && noRecord is null);
Check(scores.TryGet(43,out var ready) && ready == "ready");
Reject<ArgumentException>(() => scores.TryGet(0,out _),"key");
Console.WriteLine("PASS transfer to integer keys and nullable values");

Reject<ArgumentNullException>(() => new UniqueKeyIndex<string,int>(
    new[] { Entry("valid",1),Entry<string,int>(null!,2) },StringComparer.Ordinal,ValidCode),"key");
Check(index.Count == 2 && index.TryGet("S01",out var retainedZero) && retainedZero == 0);
Console.WriteLine("PASS null key rejects construction after valid entry");

var enumerationFailure = new InvalidOperationException("Synthetic source enumeration failure");
bool disposed = false;
int yielded = 0;
IEnumerable<KeyValuePair<string,int>> BrokenSource()
{
    try
    {
        yielded++;
        yield return Entry("NEW",99);
        throw enumerationFailure;
    }
    finally { disposed = true; }
}
UniqueKeyIndex<string,int>? failedIndex = null;
try
{
    failedIndex = new UniqueKeyIndex<string,int>(BrokenSource(),StringComparer.Ordinal,ValidCode);
    throw new Exception("Expected source enumeration failure");
}
catch (InvalidOperationException e) when (ReferenceEquals(e,enumerationFailure)) { }
Check(yielded == 1 && disposed && failedIndex is null);
Check(index.Count == 2 && index.TryGet("S02",out var retainedTwelve) && retainedTwelve == 12);
Check(!index.TryGet("NEW",out _));
Console.WriteLine("PASS late source failure preserves existing snapshot and disposes enumeration");

 // Validity must be invariant across keys that the comparer considers equal.
var canonicalOnly = new UniqueKeyIndex<string,int>(
    new[] { Entry("ABC",7) },StringComparer.OrdinalIgnoreCase,
    k => k == k.ToUpperInvariant());
Check(canonicalOnly.TryGet("ABC",out var canonicalValue) && canonicalValue == 7);
Reject<ArgumentException>(() => canonicalOnly.TryGet("abc",out _),"key");
var equivalentValidity = new UniqueKeyIndex<string,int>(
    new[] { Entry("ABC",7) },StringComparer.OrdinalIgnoreCase,
    k => k.StartsWith("A",StringComparison.OrdinalIgnoreCase));
Check(equivalentValidity.TryGet("abc",out var equivalentValue) && equivalentValue == 7);
Reject<ArgumentException>(() => equivalentValidity.TryGet("B",out _),"key");
Console.WriteLine("PASS comparer and validity contract counterexample and compatible predicate");
