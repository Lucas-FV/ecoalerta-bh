import { useEffect, useState } from 'react'
import { buscarBairros, type Bairro } from './dados'

export function Busca({ aoEscolher }: { aoEscolher: (bairro: Bairro) => void }) {
  const [bairros, setBairros] = useState<Bairro[] | null>([])
  const [termo, setTermo] = useState('')
  const [aberta, setAberta] = useState(false)

  useEffect(() => {
    fetch(`${import.meta.env.BASE_URL}bairros.json`)
      .then((r) => (r.ok ? r.json() : Promise.reject(r.status)))
      .then(setBairros)
      .catch(() => setBairros(null))
  }, [])

  const achados = buscarBairros(bairros ?? [], termo)
  const escolher = (bairro: Bairro) => {
    setTermo(bairro.nome)
    setAberta(false)
    aoEscolher(bairro)
  }

  return (
    <form
      className="busca"
      role="search"
      onSubmit={(e) => {
        e.preventDefault()
        if (achados[0]) escolher(achados[0])
      }}
    >
      <label htmlFor="bairro">Buscar bairro de BH</label>
      <input
        id="bairro"
        type="search"
        autoComplete="off"
        placeholder="Ex.: Venda Nova"
        value={termo}
        onFocus={() => setAberta(true)}
        onChange={(e) => {
          setTermo(e.target.value)
          setAberta(true)
        }}
        onKeyDown={(e) => e.key === 'Escape' && setAberta(false)}
      />
      {aberta && achados.length > 0 && (
        <ul>
          {achados.map((b) => (
            <li key={b.nome}>
              <button type="button" onClick={() => escolher(b)}>
                {b.nome} <small>{b.regional}</small>
              </button>
            </li>
          ))}
        </ul>
      )}
      <div role="status">
        {bairros === null && <p>Não foi possível carregar a lista de bairros. Toque no mapa.</p>}
        {bairros !== null && aberta && termo.trim() && achados.length === 0 && (
          <p>Local não coberto. O EcoAlerta só inclui bairros de Belo Horizonte.</p>
        )}
      </div>
    </form>
  )
}
