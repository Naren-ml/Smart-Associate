import { useMemo, useState } from "react";
import { CalendarDays, ChevronLeft, ChevronRight } from "lucide-react";

const formatMonth = (month) => {
  const [year, monthNumber] = month.split("-").map(Number);
  return new Date(year, monthNumber - 1, 1).toLocaleDateString(undefined, {
    month: "long",
    year: "numeric",
  });
};

const shiftMonth = (month, offset) => {
  const [year, monthNumber] = month.split("-").map(Number);
  const shifted = new Date(year, monthNumber - 1 + offset, 1);
  return `${shifted.getFullYear()}-${String(shifted.getMonth() + 1).padStart(2, "0")}`;
};

function TaxCalendar({ month, events, loading, onMonthChange }) {
  const [selectedDate, setSelectedDate] = useState(`${month}-01`);
  const [year, monthNumber] = month.split("-").map(Number);
  const daysInMonth = new Date(year, monthNumber, 0).getDate();
  const firstWeekday = new Date(year, monthNumber - 1, 1).getDay();
  const today = new Date();
  const todayString = `${today.getFullYear()}-${String(today.getMonth() + 1).padStart(2, "0")}-${String(today.getDate()).padStart(2, "0")}`;

  const eventsByDate = useMemo(() => {
    const grouped = new Map();
    events.forEach((event) => {
      if (!event.due_date) return;
      const current = grouped.get(event.due_date) || [];
      grouped.set(event.due_date, [...current, event]);
    });
    return grouped;
  }, [events]);

  const selectedEvents = eventsByDate.get(selectedDate) || [];
  const cells = [
    ...Array.from({ length: firstWeekday }, (_, index) => ({ key: `blank-${index}` })),
    ...Array.from({ length: daysInMonth }, (_, index) => {
      const day = index + 1;
      const date = `${month}-${String(day).padStart(2, "0")}`;
      return { key: date, date, day };
    }),
  ];

  return (
    <section className="tax-calendar-card" aria-labelledby="tax-calendar-title">
      <div className="tax-calendar-header">
        <div className="tax-calendar-title">
          <CalendarDays size={19} />
          <div>
            <h2 id="tax-calendar-title">Tax Calendar</h2>
            <p>GST and TDS filing tasks with due dates</p>
          </div>
        </div>
        <div className="tax-calendar-controls">
          <button type="button" className="btn btn-secondary btn-sm" aria-label="Previous month" onClick={() => onMonthChange(shiftMonth(month, -1))}>
            <ChevronLeft size={16} />
          </button>
          <strong aria-live="polite">{formatMonth(month)}</strong>
          <button type="button" className="btn btn-secondary btn-sm" aria-label="Next month" onClick={() => onMonthChange(shiftMonth(month, 1))}>
            <ChevronRight size={16} />
          </button>
          <button type="button" className="btn btn-secondary btn-sm" onClick={() => onMonthChange(todayString.slice(0, 7))}>
            Today
          </button>
        </div>
      </div>

      <div className="tax-calendar-content">
        <div className="tax-calendar-month">
          <div className="tax-calendar-weekdays" aria-hidden="true">
            {["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"].map((day) => <span key={day}>{day}</span>)}
          </div>
          <div className="tax-calendar-days">
            {cells.map((cell) => cell.date ? (
              <button
                type="button"
                key={cell.key}
                className={`tax-calendar-day${selectedDate === cell.date ? " selected" : ""}${cell.date === todayString ? " today" : ""}${eventsByDate.has(cell.date) ? " has-events" : ""}`}
                onClick={() => setSelectedDate(cell.date)}
                aria-label={`${cell.date}${eventsByDate.has(cell.date) ? `, ${eventsByDate.get(cell.date).length} filing task(s)` : ""}`}
                aria-pressed={selectedDate === cell.date}
              >
                <span>{cell.day}</span>
                {eventsByDate.has(cell.date) && <span className="tax-calendar-event-count">{eventsByDate.get(cell.date).length}</span>}
              </button>
            ) : <span className="tax-calendar-day empty" key={cell.key} />)}
          </div>
        </div>

        <div className="tax-calendar-events">
          <h3>{new Date(`${selectedDate}T00:00:00`).toLocaleDateString(undefined, { weekday: "long", day: "numeric", month: "long" })}</h3>
          {loading ? (
            <p className="tax-calendar-empty">Loading calendar…</p>
          ) : selectedEvents.length === 0 ? (
            <p className="tax-calendar-empty">No filing tasks due on this date.</p>
          ) : (
            <ul>
              {selectedEvents.map((event) => (
                <li key={event.id} className="tax-calendar-event">
                  <span className={`tax-category-badge ${event.category.toLowerCase()}`}>{event.category}</span>
                  <div>
                    <strong>{event.title}</strong>
                    <span>{event.status}{event.assignee?.name ? ` · ${event.assignee.name}` : ""}</span>
                  </div>
                </li>
              ))}
            </ul>
          )}
        </div>
      </div>
    </section>
  );
}

export default TaxCalendar;
