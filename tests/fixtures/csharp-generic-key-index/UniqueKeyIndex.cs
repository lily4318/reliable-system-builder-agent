using System.Diagnostics.CodeAnalysis;

namespace GenericKeyIndexLab;

// Read-only snapshot of key/value associations, not a deep clone of mutable values.
// Comparer and key equality must remain stable for the snapshot lifetime.
public sealed class UniqueKeyIndex<TKey, TValue> where TKey : notnull
{
    private readonly Dictionary<TKey, TValue> entries;
    private readonly Func<TKey, bool> validKey;

    public UniqueKeyIndex(IEnumerable<KeyValuePair<TKey, TValue>> source,
                          IEqualityComparer<TKey> comparer,
                          Func<TKey, bool> validKey)
    {
        ArgumentNullException.ThrowIfNull(source);
        ArgumentNullException.ThrowIfNull(comparer);
        ArgumentNullException.ThrowIfNull(validKey);
        this.validKey = validKey;
        var candidate = new Dictionary<TKey, TValue>(comparer);
        foreach (var pair in source)
        {
            Validate(pair.Key);
            if (!candidate.TryAdd(pair.Key, pair.Value))
                throw new ArgumentException("Duplicate key under the supplied comparer.", nameof(source));
        }
        entries = candidate;
    }

    public int Count => entries.Count;

    public bool TryGet(TKey key, [MaybeNullWhen(false)] out TValue value)
    {
        Validate(key);
        return entries.TryGetValue(key, out value);
    }

    private void Validate(TKey key)
    {
        ArgumentNullException.ThrowIfNull(key);
        if (!validKey(key))
            throw new ArgumentException("Key violates the domain contract.", nameof(key));
    }
}
