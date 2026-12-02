import { Icon } from "./Icon";

/** Native buttons preserve keyboard access and expose the current selection. */
export default function ChoiceGroup<T extends string>({ label, options, value, onChange, disabled = false }: {
  label: string; options: readonly { value: T; label: string }[]; value: T | null;
  onChange: (value: T) => void; disabled?: boolean;
}) {
  return <div className="choice-group" role="group" aria-label={label}>
    {options.map(option => <button type="button" key={option.value} aria-pressed={value === option.value} disabled={disabled} onClick={() => onChange(option.value)}>
      <span className="choice-indicator" aria-hidden="true">{value === option.value && <Icon name="check" size={13} />}</span>
      <span>{option.label}</span>
    </button>)}
  </div>;
}
