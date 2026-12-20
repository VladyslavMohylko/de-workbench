import { Fragment, useState } from "react";
import EditableCell from "./EditableCell.jsx";
import PartDetails from "./PartDetails.jsx";
import PickCell from "./PickCell.jsx";

const CONDITIONS = ["new", "remanufactured", "used"].map((value) => ({ value, label: value }));

export default function PartsTable({ parts, choices, onSave }) {
  const [openIds, setOpenIds] = useState([]);

  function toggle(partId) {
    setOpenIds((ids) => (ids.includes(partId) ? ids.filter((id) => id !== partId) : [...ids, partId]));
  }

  return (
    <div className="table-box">
      <table className="parts">
        <thead>
          <tr>
            <th scope="col">ID</th>
            <th scope="col">Part and SKU</th>
            <th scope="col">Category</th>
            <th scope="col">Manufacturer</th>
            <th scope="col">Made in</th>
            <th scope="col" className="number">Price</th>
            <th scope="col" className="number">In stock</th>
            <th scope="col">Availability</th>
            <th scope="col">Condition</th>
            <th scope="col">Warehouse</th>
            <th scope="col">Fits</th>
          </tr>
        </thead>
        <tbody>
          {parts.map((part) => {
            const open = openIds.includes(part.part_id);
            const save = (buildChanges) => onSave(part.part_id, buildChanges);
            const field = (name) => ({
              label: `${name.replaceAll("_", " ")} of part ${part.part_id}`,
              value: part[name],
              onSave: (value) => save(() => ({ [name]: value })),
            });
            const pick = (name) => ({ part, field: name, choices: choices[name], onSave: save });

            return (
              <Fragment key={part.part_id}>
                <tr className={open ? "open" : undefined}>
                  <td className="id">{part.part_id}</td>
                  <td className="name">
                    <EditableCell {...field("name")} />
                    <span className="sku">
                      <EditableCell {...field("sku")} />
                    </span>
                  </td>
                  <td><PickCell {...pick("category")} /></td>
                  <td><PickCell {...pick("manufacturer")} /></td>
                  <td><PickCell {...pick("country_of_production")} /></td>
                  <td className="number">
                    <EditableCell {...field("price")} type="number">
                      {part.price.toFixed(2)} <small>{part.currency.code}</small>
                    </EditableCell>
                  </td>
                  <td className="number"><EditableCell {...field("quantity_on_hand")} type="number" /></td>
                  <td>
                    <span className={part.is_available ? "badge yes" : "badge no"}>
                      {part.is_available ? "In stock" : "Out of stock"}
                    </span>
                  </td>
                  <td><EditableCell {...field("condition")} type="select" options={CONDITIONS} /></td>
                  <td><PickCell {...pick("warehouse")} /></td>
                  <td>
                    <button
                      type="button"
                      className="toggle"
                      aria-expanded={open}
                      aria-label={`Vehicles and details of part ${part.part_id}`}
                      onClick={() => toggle(part.part_id)}
                    >
                      {part.compatibility.length} {part.compatibility.length === 1 ? "vehicle" : "vehicles"}
                    </button>
                  </td>
                </tr>
                {open && (
                  <tr className="details-row">
                    <td colSpan={11}>
                      <PartDetails part={part} field={field} pick={pick} vehicles={choices.vehicles} onSave={save} />
                    </td>
                  </tr>
                )}
              </Fragment>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}
