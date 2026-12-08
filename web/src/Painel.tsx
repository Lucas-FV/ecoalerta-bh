import { useEffect, useRef } from 'react'
import { APARENCIA, horario, nivelDe, pior, type Area, type Nivel, type Previsoes } from './dados'

export function Selo({ nivel }: { nivel: Nivel }) {
  const { icone, rotulo } = APARENCIA[nivel]
  return (
    <span className={`selo ${nivel}`}>
      <span aria-hidden="true">{icone}</span> {rotulo}
    </span>
  )
}

interface Props {
  titulo: string
  areas: Area[]
  previsoes: Previsoes
  atual: boolean
  aoFechar: () => void
}

export function Painel({ titulo, areas, previsoes, atual, aoFechar }: Props) {
  const cabecalho = useRef<HTMLHeadingElement>(null)
  useEffect(() => cabecalho.current?.focus(), [titulo])

  const propriedades = areas.map((a) => a.properties)
  const agora = pior(propriedades.map((p) => nivelDe(p, 'nivel_atual', atual)))
  const em3h = pior(propriedades.map((p) => nivelDe(p, 'nivel_3h', atual)))
  // Os fatores mostrados são os da área de maior risco.
  const critica = propriedades
    .filter((p) => nivelDe(p, 'nivel_3h', atual) === em3h)
    .sort((a, b) => (b.probabilidade_3h ?? 0) - (a.probabilidade_3h ?? 0))[0]

  return (
    <section className="painel" aria-label="Risco do local">
      <button type="button" className="fechar" onClick={aoFechar} aria-label="Fechar">
        ×
      </button>
      <h2 ref={cabecalho} tabIndex={-1}>
        {titulo}
      </h2>
      <p className="detalhe">
        Regional {propriedades[0]?.regional}
        {areas.length > 1 && `. Maior risco entre as ${areas.length} áreas do bairro`}
      </p>
      <dl className="niveis">
        <div>
          <dt>{previsoes.demonstracao ? 'Naquele momento' : 'Agora'}</dt>
          <dd>
            <Selo nivel={agora} />
          </dd>
        </div>
        <div>
          <dt>{previsoes.demonstracao ? '3 horas seguintes' : 'Próximas 3 horas'}</dt>
          <dd>
            <Selo nivel={em3h} />
          </dd>
        </div>
      </dl>
      {em3h === 'Indisponivel' ? (
        <p>
          Os dados de chuva estão desatualizados ou a fonte não respondeu, então não é possível
          estimar o risco. Isso não significa que o local está seguro.
        </p>
      ) : (
        <>
          <h3>Por que este nível?</h3>
          <ul>
            {critica?.fatores.map((f) => (
              <li key={f.codigo}>{f.texto}</li>
            ))}
          </ul>
        </>
      )}
      <p className="detalhe">
        Chuva estimada até {horario(previsoes.chuva_observada_ate)}.{' '}
        {previsoes.demonstracao ? 'Momento reproduzido:' : 'Previsão gerada em'}{' '}
        {horario(previsoes.gerado_em)}.
      </p>
    </section>
  )
}
