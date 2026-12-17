import { UFS } from '../tools/prazos/ufs'

export function UfOptions() {
  return (
    <>
      <option value="">Selecione</option>
      {UFS.map((uf) => (
        <option key={uf.code} value={uf.code}>
          {uf.name}
        </option>
      ))}
    </>
  )
}
