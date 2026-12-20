import { useState } from "react";
import EditableCell from "./EditableCell.jsx";

const MAX_VEHICLES = 6;
const FUELS = ["petrol", "diesel", "hybrid", "electric"].map((value) => ({ value, label: value }));

// 2 is shown as 2.0, as people write engine sizes.
function litres({ engine }) {
  return Number.isInteger(engine.displacement_l) ? engine.displacement_l.toFixed(1) : engine.displacement_l;
}

const COLUMNS = [
  { title: "Vendor", key: "vendor" },
  { title: "Model", key: "model" },
  { title: "Year", key: "year_of_production", type: "number" },
  { title: "Body", key: "body_type" },
  { title: "Engine", key: "code", inEngine: true },
  { title: "Fuel", key: "fuel_type", inEngine: true, type: "select", options: FUELS },
  { title: "Litres", key: "displacement_l", inEngine: true, type: "number", nullable: true, show: litres },
  { title: "Power, hp", key: "power_hp", inEngine: true, type: "number" },
];

const nameOf = (vehicle) =>
  `${vehicle.vendor} ${vehicle.model} ${vehicle.year_of_production}, ${vehicle.engine.code}`;

export default function CompatibilityTable({ part, vehicles, onSave }) {
  const [chosen, setChosen] = useState("");
  const [error, setError] = useState("");

  const listed = part.compatibility.map(nameOf);
  const addable = vehicles
    .filter((vehicle) => !listed.includes(nameOf(vehicle)))
    .sort((a, b) => nameOf(a).localeCompare(nameOf(b)));
  const full = listed.length >= MAX_VEHICLES;

  // Every change sends the complete list, because the API replaces lists as a whole.
  async function saveList(change) {
    setError("");
    try {
      await onSave((latest) => ({ compatibility: change(latest.compatibility) }));
    } catch (problem) {
      setError(problem.message);
    }
  }

  function addVehicle(event) {
    event.preventDefault();
    const vehicle = addable.find((item) => nameOf(item) === chosen);
    if (!vehicle) return setError("Choose a vehicle from the list first");
    setChosen("");
    saveList((list) => [...list, vehicle]);
  }

  return (
    <section>
      <h2>Fits these vehicles</h2>
      <table className="vehicles">
        <thead>
          <tr>
            {COLUMNS.map((column) => (
              <th key={column.key} scope="col" className={column.type === "number" ? "number" : undefined}>
                {column.title}
              </th>
            ))}
            <th scope="col"><span className="hidden">Remove</span></th>
          </tr>
        </thead>
        {/* A new key after adding or removing closes open editors, whose row number may have changed. */}
        <tbody key={listed.length}>
          {part.compatibility.map((vehicle, index) => (
            <tr key={index}>
              {COLUMNS.map((column) => (
                <td key={column.key} className={column.type === "number" ? "number" : undefined}>
                  <EditableCell
                    label={`${column.title} of vehicle ${index + 1}`}
                    value={column.inEngine ? vehicle.engine[column.key] : vehicle[column.key]}
                    type={column.type}
                    options={column.options}
                    nullable={column.nullable}
                    children={column.show?.(vehicle)}
                    onSave={(value) =>
                      onSave((latest) => ({
                        compatibility: latest.compatibility.map((item, position) =>
                          position === index ? changeVehicle(item, column, value) : item,
                        ),
                      }))
                    }
                  />
                </td>
              ))}
              <td>
                <button
                  type="button"
                  className="remove"
                  disabled={listed.length === 1}
                  title={listed.length === 1 ? "A part must fit at least one vehicle" : undefined}
                  aria-label={`Remove ${nameOf(vehicle)}`}
                  onClick={() => saveList((list) => list.filter((_, position) => position !== index))}
                >
                  Remove
                </button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>

      {full ? (
        <p className="note">A part can list up to {MAX_VEHICLES} vehicles.</p>
      ) : (
        <form className="add-vehicle" onSubmit={addVehicle}>
          <select aria-label="Vehicle to add" value={chosen} onChange={(event) => setChosen(event.target.value)}>
            <option value="">Choose a vehicle…</option>
            {addable.map((vehicle) => (
              <option key={nameOf(vehicle)}>{nameOf(vehicle)}</option>
            ))}
          </select>
          <button type="submit" className="button">Add vehicle</button>
        </form>
      )}
      {error && <p className="cell-error" role="alert">{error}</p>}
    </section>
  );
}

function changeVehicle(vehicle, column, value) {
  return column.inEngine
    ? { ...vehicle, engine: { ...vehicle.engine, [column.key]: value } }
    : { ...vehicle, [column.key]: value };
}
