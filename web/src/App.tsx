import { useCallback, useEffect, useMemo, useState } from 'react'
import { Busca } from './Busca'
import {
  avisoDemonstracao,
  conferirModo,
  estaAtual,
  horario,
  type Area,
  type Bairro,
  type Nivel,
  type Previsoes,
} from './dados'
import { Mapa } from './Mapa'
import { Painel, Selo } from './Painel'
import { Sobre } from './Sobre'

const NIVEIS: Nivel[] = ['Seguro', 'Atencao', 'Perigo', 'Indisponivel']
const TEMPORAL = new URLSearchParams(location.search).get('modo') === 'temporal'
const ARQUIVO = TEMPORAL ? 'temporal.geojson' : 'previsoes.geojson'
const SEM_SELECAO = { titulo: '', areas: [] as string[] }

export function App() {
  const [previsoes, setPrevisoes] = useState<Previsoes | null>(null)
  const [carregando, setCarregando] = useState(true)
  const [agora, setAgora] = useState(Date.now)
  const [selecao, setSelecao] = useState(SEM_SELECAO)
  const [centro, setCentro] = useState<[number, number] | null>(null)
  const [rota, setRota] = useState(location.hash)

  useEffect(() => {
    const carregar = () =>
      fetch(import.meta.env.BASE_URL + ARQUIVO, { cache: 'no-cache' })
        .then((r) => (r.ok ? r.json() : Promise.reject(r.status)))
        .then((dados) => setPrevisoes(conferirModo(dados, TEMPORAL)))
        // Mantém o último arquivo: a idade dele decide se ainda vale.
        .catch(() => undefined)
        .finally(() => {
          setAgora(Date.now())
          setCarregando(false)
        })
    carregar()
    const busca = setInterval(carregar, 5 * 60_000)
    const relogio = setInterval(() => setAgora(Date.now()), 30_000)
    const aoNavegar = () => setRota(location.hash)
    addEventListener('hashchange', aoNavegar)
    return () => {
      clearInterval(busca)
      clearInterval(relogio)
      removeEventListener('hashchange', aoNavegar)
    }
  }, [])

  const atual = estaAtual(previsoes, agora)
  const aviso = TEMPORAL ? (avisoDemonstracao(previsoes) ?? 'Modo demonstração') : null
  useEffect(() => {
    document.title = aviso ? `${aviso} | EcoAlerta BH` : 'EcoAlerta BH'
  }, [aviso])
  const comDados = atual && previsoes!.features.some((f) => f.properties.status === 'ok')
  const areas = useMemo(
    () => previsoes?.features.filter((f) => selecao.areas.includes(f.properties.area_id)) ?? [],
    [previsoes, selecao],
  ) as Area[]

  const escolherBairro = (bairro: Bairro) => {
    setSelecao({ titulo: bairro.nome, areas: bairro.areas })
    setCentro([...bairro.centro])
  }
  const escolherArea = useCallback(({ properties }: Area) => {
    setSelecao({
      titulo: `${properties.bairro} (área ${properties.area_id})`,
      areas: [properties.area_id],
    })
  }, [])

  return (
    <>
      {aviso && (
        <p className="faixa" role="alert">
          <strong>{aviso}.</strong> Não é a previsão de hoje.{' '}
          <a href={import.meta.env.BASE_URL}>Voltar à previsão de agora</a>
        </p>
      )}
      <header>
        <h1>
          <a href="#/">EcoAlerta BH</a>
        </h1>
        <nav>{rota === '#/sobre' ? <a href="#/">Mapa</a> : <a href="#/sobre">Sobre o modelo</a>}</nav>
      </header>
      {rota === '#/sobre' ? (
        <Sobre />
      ) : (
        <main className="consulta">
          <div className="lateral">
            <Busca aoEscolher={escolherBairro} />
            <div role="status">
              {!carregando && !comDados && (
                <p className="alerta">
                  <strong>? Dados indisponíveis.</strong> Não há dados de chuva atualizados. Isso
                  não significa que a cidade está segura.
                </p>
              )}
            </div>
            {previsoes && (
              <p className="detalhe atualizacao">
                {previsoes.demonstracao
                  ? 'Reprodução do risco para as 3 horas seguintes a'
                  : 'Risco de alagamento nas próximas 3 horas. Atualizado em'}{' '}
                {horario(previsoes.gerado_em)}; chuva estimada até{' '}
                {horario(previsoes.chuva_observada_ate)}.
              </p>
            )}
            {!TEMPORAL && (
              <a className="ver-temporal" href="?modo=temporal">
                Ver demonstração de temporal
              </a>
            )}
            <ul className="legenda" aria-label="Legenda">
              {NIVEIS.map((n) => (
                <li key={n}>
                  <Selo nivel={n} />
                </li>
              ))}
            </ul>
            <details className="como-usar">
              <summary>Como usar</summary>
              <ol>
                <li>Busque seu bairro ou toque numa área do mapa.</li>
                <li>Veja o nível agora e nas próximas 3 horas, e o motivo.</li>
                <li>
                  Em "Perigo", evite a área e não atravesse ruas alagadas. Em emergência, ligue 199
                  ou 193.
                </li>
              </ol>
              <p>De longe, o mapa mostra o pior nível de cada regional. Aproxime para ver as áreas.</p>
            </details>
            {previsoes && areas.length > 0 && (
              <Painel
                titulo={selecao.titulo}
                areas={areas}
                previsoes={previsoes}
                atual={atual}
                aoFechar={() => setSelecao(SEM_SELECAO)}
              />
            )}
          </div>
          <Mapa
            previsoes={previsoes}
            atual={atual}
            selecao={selecao.areas}
            centro={centro}
            aoSelecionar={escolherArea}
          />
        </main>
      )}
      <footer>
        <p>
          <strong>Estimativa, não garantia.</strong> Emergência: <a href="tel:199">Defesa Civil 199</a>{' '}
          · <a href="tel:193">Bombeiros 193</a> · Alertas: <a href="sms:40199">SMS com seu CEP para 40199</a>
        </p>
      </footer>
    </>
  )
}
