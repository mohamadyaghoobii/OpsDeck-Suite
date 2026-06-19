type Props = {
  name: string
  module: string
  description: string
  active: boolean
  onSelect: () => void
}

export function ModuleCard({ name, module, description, active, onSelect }: Props) {
  return (
    <button className={active ? "module-card active" : "module-card"} onClick={onSelect}>
      <span>{module}</span>
      <strong>{name}</strong>
      <small>{description}</small>
    </button>
  )
}
