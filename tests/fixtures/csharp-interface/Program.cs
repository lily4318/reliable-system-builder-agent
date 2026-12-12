using System.Text.Json;
using Microsoft.AspNetCore.Mvc;
using Microsoft.Data.Sqlite;
using Waitlist;

namespace InterfaceChecks;

internal sealed record Booking(long Id, long Slot, long Order, bool Eligible, string Status);

// Single-threaded reference implementation used only by this contract exercise.
internal sealed class MemoryStore(IEnumerable<Booking> seed) : IWaitlistStore
{
    private readonly Dictionary<long, Booking> bookings = seed.ToDictionary(row => row.Id);
    private readonly Dictionary<long, CancellationResult> receipts = new();

    public EligibilityReviewStatus ReviewEligibility(long bookingId, bool eligible)
    {
        if (!bookings.TryGetValue(bookingId, out var row))
            return EligibilityReviewStatus.Missing;
        if (row.Status != "waiting")
            return EligibilityReviewStatus.NotWaiting;

        bookings[bookingId] = row with { Eligible = eligible };
        return EligibilityReviewStatus.Updated;
    }

    public CancellationResult CancelAndPromote(long bookingId)
    {
        if (receipts.TryGetValue(bookingId, out var receipt))
            return receipt;
        if (!bookings.TryGetValue(bookingId, out var row))
            return new(CancellationStatus.Missing);
        if (row.Status != "confirmed")
            return new(CancellationStatus.NotConfirmed);

        var next = bookings.Values
            .Where(candidate => candidate.Slot == row.Slot && candidate.Eligible && candidate.Status == "waiting")
            .OrderBy(candidate => candidate.Order).ThenBy(candidate => candidate.Id).FirstOrDefault();
        bookings[bookingId] = row with { Status = "cancelled" };
        if (next is not null)
            bookings[next.Id] = next with { Status = "confirmed" };
        var result = new CancellationResult(CancellationStatus.Completed, next?.Id);
        receipts.Add(bookingId, result);
        return result;
    }
}

// All required members exist. A caller must still reject an incorrect result.
internal sealed class WrongStatusStore(IWaitlistStore source) : IWaitlistStore
{
    public EligibilityReviewStatus ReviewEligibility(long id, bool eligible) =>
        source.ReviewEligibility(id, eligible);
    public CancellationResult CancelAndPromote(long id) => new(CancellationStatus.Missing);
}

internal sealed class ContractMismatch(string step, object? expected, object? actual)
    : Exception($"{step}: expected {expected}, got {actual}")
{
    public string Step { get; } = step;
}

internal static class Program
{
    private static readonly Booking[] Seed = [
        new(10, 1, 1, true, "confirmed"), new(11, 1, 2, true, "waiting"),
        new(12, 1, 3, false, "waiting"), new(13, 1, 4, true, "waiting"),
        new(90, 2, 1, true, "confirmed")];

    private static void Equal<T>(string step, T expected, T actual)
    {
        if (!EqualityComparer<T>.Default.Equals(expected, actual))
            throw new ContractMismatch(step, expected, actual);
    }

    private static (int Code, long? Promoted) Cancel(BookingsController controller, long id)
    {
        var response = controller.Cancel(id);
        if (response is StatusCodeResult status)
            return (status.StatusCode, null);
        if (response is OkObjectResult success)
        {
            var value = JsonSerializer.SerializeToElement(success.Value).GetProperty("PromotedBookingId");
            return (200, value.ValueKind == JsonValueKind.Null ? null : value.GetInt64());
        }
        throw new InvalidOperationException("Unexpected response type");
    }

    private static void CheckContract(IWaitlistStore store)
    {
        var caller = new BookingsController(store);
        Equal("invalid ID", (400, (long?)null), Cancel(caller, 0));
        Equal("missing ID", (404, (long?)null), Cancel(caller, 999));
        Equal("waiting cancellation", (409, (long?)null), Cancel(caller, 12));
        Equal("missing review", EligibilityReviewStatus.Missing, store.ReviewEligibility(999, true));
        Equal("confirmed review", EligibilityReviewStatus.NotWaiting, store.ReviewEligibility(10, true));
        Equal("revoke", EligibilityReviewStatus.Updated, store.ReviewEligibility(11, false));
        Equal("approve", EligibilityReviewStatus.Updated, store.ReviewEligibility(12, true));
        Equal("eligible promotion", (200, (long?)12), Cancel(caller, 10));
        Equal("replay", (200, (long?)12), Cancel(caller, 10));
        Equal("new state", EligibilityReviewStatus.NotWaiting, store.ReviewEligibility(12, false));
        Equal("other slot", (200, (long?)null), Cancel(caller, 90));
        Equal("next promotion", (200, (long?)13), Cancel(caller, 12));
    }

    private static void Main(string[] args)
    {
        var connectionString = new SqliteConnectionStringBuilder {
            DataSource = args[1], Pooling = false
        }.ToString();
        using (var db = new SqliteConnection(connectionString))
        {
            db.Open();
            using var schema = db.CreateCommand();
            schema.CommandText = File.ReadAllText(args[0]);
            schema.ExecuteNonQuery();
            foreach (var row in Seed)
            {
                using var insert = db.CreateCommand();
                insert.CommandText = "INSERT INTO booking(id,slot_id,queue_sequence,eligible,status) VALUES($id,$slot,$order,$eligible,$status)";
                insert.Parameters.AddWithValue("$id", row.Id);
                insert.Parameters.AddWithValue("$slot", row.Slot);
                insert.Parameters.AddWithValue("$order", row.Order);
                insert.Parameters.AddWithValue("$eligible", row.Eligible ? 1 : 0);
                insert.Parameters.AddWithValue("$status", row.Status);
                insert.ExecuteNonQuery();
            }
        }

        CheckContract(new SqliteWaitlistStore(connectionString));
        Console.WriteLine("SQLite contract passed");
        CheckContract(new MemoryStore(Seed));
        Console.WriteLine("Memory contract passed");

        try
        {
            CheckContract(new WrongStatusStore(new MemoryStore(Seed)));
        }
        catch (ContractMismatch error) when (error.Step == "waiting cancellation")
        {
            Console.WriteLine("Wrong behavior rejected at waiting cancellation");
            return;
        }
        throw new InvalidOperationException("Expected the behavior check to reject the wrong status");
    }
}
