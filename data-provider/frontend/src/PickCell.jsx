import EditableCell from "./EditableCell.jsx";

// A category, manufacturer, country... is a small object. The user picks one from the list
// and the whole object is replaced, so its name, code and other fields always belong together.
const LABELS = {
  category: (item) => item.name,
  manufacturer: (item) => item.name,
  country_of_production: (item) => item.name,
  currency: (item) => `${item.code} (${item.name})`,
  warehouse: (item) => item.city,
  supplier: (item) => item.name,
};

export default function PickCell({ part, field, choices, onSave }) {
  const labelOf = LABELS[field];
  const current = labelOf(part[field]);
  const items = new Map(choices.map((item) => [labelOf(item), item]));
  items.set(current, part[field]); // also when somebody set an unknown value through the API
  const options = [...items.keys()].sort().map((label) => ({ value: label, label }));

  return (
    <EditableCell
      label={`${field.replaceAll("_", " ")} of part ${part.part_id}`}
      value={current}
      type="select"
      options={options}
      onSave={(label) => onSave(() => ({ [field]: items.get(label) }))}
    />
  );
}
