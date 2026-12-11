export default function SeatGrid({ totalSeats, availableSeats, selectedCount, onSelectCount }) {
  const displaySeats = Math.min(totalSeats, 40);
  const bookedCount = Math.max(0, totalSeats - availableSeats);

  return (
    <div className="rounded-2xl border border-slate-200 bg-slate-50/80 p-5">
      <div className="mb-4 flex flex-wrap items-center justify-between gap-2 text-xs text-slate-600">
        <div>
          <h3 className="text-sm font-bold text-slate-900">Seat Map Preview</h3>
          <p className="text-xs text-slate-500">Click any available seat to set your ticket count (first {displaySeats} shown)</p>
        </div>
        <div className="flex items-center gap-3">
          <span className="flex items-center gap-1.5">
            <span className="inline-block h-3 w-3 rounded border border-emerald-500 bg-emerald-100" /> Available
          </span>
          <span className="flex items-center gap-1.5">
            <span className="inline-block h-3 w-3 rounded border border-indigo-600 bg-indigo-600" /> Selected
          </span>
          <span className="flex items-center gap-1.5">
            <span className="inline-block h-3 w-3 rounded border border-slate-300 bg-slate-200" /> Booked
          </span>
        </div>
      </div>

      {/* Stage / Podium Curve */}
      <div className="mb-5 text-center">
        <div className="mx-auto h-2 w-3/4 rounded-t-full bg-gradient-to-r from-indigo-200 via-indigo-500 to-indigo-200" />
        <span className="mt-1 inline-block text-[10px] font-bold uppercase tracking-[0.25em] text-slate-400">
          Stage / Main Screen
        </span>
      </div>

      <div className="grid grid-cols-8 gap-2 sm:grid-cols-10">
        {Array.from({ length: displaySeats }, (_, idx) => {
          const isBooked = idx < bookedCount;
          const isSelected = !isBooked && idx - bookedCount < selectedCount;
          const rowChar = String.fromCharCode(65 + Math.floor(idx / 10));
          const colNum = (idx % 10) + 1;
          return (
            <button
              key={idx}
              type="button"
              disabled={isBooked}
              onClick={() => {
                if (!isBooked) {
                  onSelectCount(idx - bookedCount + 1);
                }
              }}
              className={`flex h-9 w-full items-center justify-center rounded-lg border text-[11px] font-bold transition ${
                isBooked
                  ? 'cursor-not-allowed border-slate-200 bg-slate-200/80 text-slate-400'
                  : isSelected
                    ? 'scale-105 border-indigo-600 bg-indigo-600 text-white shadow-sm shadow-indigo-500/30'
                    : 'border-emerald-400 bg-white text-emerald-700 hover:border-indigo-400 hover:bg-indigo-50'
              }`}
            >
              {rowChar}
              {colNum}
            </button>
          );
        })}
      </div>
    </div>
  );
}
