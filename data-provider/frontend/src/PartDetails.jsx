import CompatibilityTable from "./CompatibilityTable.jsx";
import EditableCell from "./EditableCell.jsx";
import PickCell from "./PickCell.jsx";

// Everything that does not fit into the main table: the vehicles and the remaining fields.
export default function PartDetails({ part, field, pick, vehicles, onSave }) {
  // A cell for one value inside a nested object, for example supplier.lead_time_days.
  const inner = (name, key) => ({
    label: `${name.replaceAll("_", " ")} ${key.replaceAll("_", " ")} of part ${part.part_id}`,
    value: part[name][key],
    type: "number",
    onSave: (value) => onSave((latest) => ({ [name]: { ...latest[name], [key]: value } })),
  });

  return (
    <div className="details">
      <CompatibilityTable part={part} vehicles={vehicles} onSave={onSave} />

      <section>
        <h2>More about this part</h2>
        <dl>
          <Item name="OEM number"><EditableCell {...field("oem_number")} /></Item>
          <Item name="Material"><EditableCell {...field("material")} nullable /></Item>
          <Item name="Currency"><PickCell {...pick("currency")} /></Item>
          <Item name="Warranty, months"><EditableCell {...field("warranty_months")} type="number" /></Item>
          <Item name="Supplier"><PickCell {...pick("supplier")} /></Item>
          <Item name="Delivery, days"><EditableCell {...inner("supplier", "lead_time_days")} /></Item>
          <Item name="Weight, kg"><EditableCell {...field("weight_kg")} type="number" /></Item>
          <Item name="Size, mm (L × W × H)">
            <span className="size">
              <EditableCell {...inner("dimensions_mm", "length")} /> ×
              <EditableCell {...inner("dimensions_mm", "width")} /> ×
              <EditableCell {...inner("dimensions_mm", "height")} />
            </span>
          </Item>
          <Item name="Tags, separated by commas" wide>
            <EditableCell
              label={`tags of part ${part.part_id}`}
              value={part.tags.join(", ")}
              nullable
              onSave={(text) => onSave(() => ({ tags: splitTags(text) }))}
            />
          </Item>
          <Item name="Description" wide><EditableCell {...field("description")} nullable /></Item>
          <Item name="Created"><span className="fixed">{showTime(part.created_at)}</span></Item>
          <Item name="Last change"><span className="fixed">{showTime(part.updated_at)}</span></Item>
        </dl>
      </section>
    </div>
  );
}

function Item({ name, wide, children }) {
  return (
    <div className={wide ? "wide" : undefined}>
      <dt>{name}</dt>
      <dd>{children}</dd>
    </div>
  );
}

function splitTags(text) {
  return (text ?? "").split(",").map((tag) => tag.trim()).filter(Boolean);
}

function showTime(isoTime) {
  return `${isoTime.slice(0, 16).replace("T", " ")} UTC`;
}
