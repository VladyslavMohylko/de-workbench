import { useEffect, useId, useRef, useState } from "react";

/**
 * A value that turns into an input when clicked.
 *
 * type     "text", "number" or "select" (needs options: [{ value, label }])
 * nullable an empty input is saved as null
 * children how the value looks when it is not being edited
 * onSave   gets the new value, returns a promise; a rejected promise shows its error message
 */
export default function EditableCell({ label, value, type = "text", options, nullable, children, onSave }) {
  const [editing, setEditing] = useState(false);
  const [draft, setDraft] = useState("");
  const [error, setError] = useState("");
  const inputRef = useRef(null);
  const buttonRef = useRef(null);
  const saving = useRef(false); // Enter and blur can both ask to save; only the first one counts
  const returnFocus = useRef(false);
  const errorId = useId();

  useEffect(() => {
    if (!editing) {
      if (returnFocus.current) buttonRef.current.focus();
      returnFocus.current = false;
      return;
    }
    inputRef.current.focus();
    if (type === "select") {
      // Open the list right away. Older browsers cannot do this, there a second click opens it.
      try {
        inputRef.current.showPicker();
      } catch {}
    } else {
      inputRef.current.select();
    }
  }, [editing, type]);

  function open() {
    setDraft(String(value ?? ""));
    setError("");
    setEditing(true);
  }

  function close() {
    // Keyboard users continue where they were, unless they have already moved to another cell.
    returnFocus.current = document.activeElement === inputRef.current;
    setEditing(false);
  }

  async function save(text) {
    if (saving.current) return;
    const { newValue, problem } = readInput(text, type, nullable);
    if (problem) return setError(problem);
    if (newValue === value) return close();

    saving.current = true;
    try {
      await onSave(newValue);
      close();
    } catch (failure) {
      setError(failure.message);
    }
    saving.current = false;
  }

  if (!editing) {
    const empty = value === null || value === "";
    return (
      <button ref={buttonRef} type="button" className="cell" aria-label={`Edit ${label}: ${empty ? "empty" : value}`} onClick={open}>
        {empty ? <span className="no-value">empty</span> : (children ?? value)}
      </button>
    );
  }

  const inputProps = {
    ref: inputRef,
    value: draft,
    "aria-label": label,
    "aria-invalid": error !== "",
    "aria-describedby": error ? errorId : undefined,
    onBlur: () => save(draft),
    onKeyDown: (event) => {
      if (event.key === "Escape") close();
      if (event.key === "Enter") {
        event.preventDefault();
        save(draft);
      }
    },
  };

  return (
    <span className="editor">
      {type === "select" ? (
        <select
          {...inputProps}
          onChange={(event) => {
            setDraft(event.target.value);
            save(event.target.value);
          }}
        >
          {options.map((option) => (
            <option key={option.value} value={option.value}>
              {option.label}
            </option>
          ))}
        </select>
      ) : (
        <input
          {...inputProps}
          type="text"
          size={1} // the cell decides the width, so columns do not jump
          inputMode={type === "number" ? "decimal" : undefined}
          onChange={(event) => setDraft(event.target.value)}
        />
      )}
      {error && (
        <span id={errorId} className="cell-error" role="alert">
          {error}
        </span>
      )}
    </span>
  );
}

// Turns the typed text into the value to save. The server checks everything else (ranges, formats).
function readInput(text, type, nullable) {
  const trimmed = text.trim();
  if (trimmed === "") return nullable ? { newValue: null } : { problem: "Please enter a value" };
  if (type !== "number") return { newValue: trimmed };
  const number = Number(trimmed);
  return Number.isFinite(number) ? { newValue: number } : { problem: "Please enter a number, like 12 or 12.5" };
}
