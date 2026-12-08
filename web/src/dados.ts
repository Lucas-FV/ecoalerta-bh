import type { Feature, FeatureCollection, MultiPolygon, Polygon } from 'geojson'

export type Nivel = 'Seguro' | 'Atencao' | 'Perigo' | 'Indisponivel'

export interface Propriedades {
  area_id: string
  bairro: string
  regional: string
  status: 'ok' | 'indisponivel'
  nivel_atual: string | null
  nivel_3h: string | null
  probabilidade_3h: number | null
  fatores: { codigo: string; texto: string }[]
}

export type Area = Feature<Polygon | MultiPolygon, Propriedades>

export interface Previsoes extends FeatureCollection<Polygon | MultiPolygon, Propriedades> {
  gerado_em: string
  chuva_observada_ate: string | null
  previsao_meteo_ate: string | null
  versao_modelo: string
  limite_idade_min: number
  /** Reprodução de um dia passado: a faixa de aviso é obrigatória. */
  demonstracao?: true
}

export interface Bairro {
  nome: string
  regional: string
  centro: [number, number]
  areas: string[]
}

export const APARENCIA: Record<Nivel, { rotulo: string; icone: string; cor: string }> = {
  Seguro: { rotulo: 'Seguro', icone: '✓', cor: '#2e7d32' },
  Atencao: { rotulo: 'Atenção', icone: '!', cor: '#f9a825' },
  Perigo: { rotulo: 'Perigo', icone: '⚠︎', cor: '#b71c1c' },
  Indisponivel: { rotulo: 'Dados indisponíveis', icone: '?', cor: '#616161' },
}

/** Segunda barreira do RF19: o site confere a idade do arquivo por conta própria. */
export function estaAtual(previsoes: Previsoes | null, agora: number): boolean {
  if (!previsoes) return false
  // Na demonstração, gerado_em é o instante reproduzido, e a faixa no topo avisa disso.
  if (previsoes.demonstracao === true) return true
  const idadeMin = (agora - Date.parse(previsoes.gerado_em)) / 60_000
  // Tolera 5 min de diferença de relógio. Data inválida vira NaN e reprova.
  return idadeMin >= -5 && idadeMin <= previsoes.limite_idade_min
}

export function nivelDe(
  area: Propriedades,
  campo: 'nivel_atual' | 'nivel_3h',
  atual: boolean,
): Nivel {
  const valor = area[campo]
  if (!atual || area.status !== 'ok') return 'Indisponivel'
  return valor === 'Seguro' || valor === 'Atencao' || valor === 'Perigo' ? valor : 'Indisponivel'
}

// "Indisponivel" pesa mais que "Seguro": um grupo com dado faltando nunca aparece como seguro.
const GRAVIDADE: Record<Nivel, number> = { Seguro: 0, Indisponivel: 1, Atencao: 2, Perigo: 3 }

export function pior(niveis: Nivel[]): Nivel {
  if (niveis.length === 0) return 'Indisponivel'
  return niveis.reduce((a, b) => (GRAVIDADE[b] > GRAVIDADE[a] ? b : a))
}

const formatoHorario = new Intl.DateTimeFormat('pt-BR', {
  day: '2-digit',
  month: '2-digit',
  year: 'numeric',
  hour: '2-digit',
  minute: '2-digit',
  timeZone: 'America/Sao_Paulo',
})
const formatoData = new Intl.DateTimeFormat('pt-BR', { timeZone: 'America/Sao_Paulo' })

export const horario = (iso: string | null) =>
  iso ? formatoHorario.format(new Date(iso)) : 'indisponível'

/** Impede que a reprodução do temporal apareça como previsão de hoje, e vice-versa. */
export function conferirModo(previsoes: Previsoes, temporal: boolean): Previsoes {
  if ((previsoes.demonstracao === true) !== temporal) throw new Error('arquivo do outro modo')
  return previsoes
}

/** Texto da faixa de aviso; null fora do modo demonstração. */
export function avisoDemonstracao(previsoes: Previsoes | null): string | null {
  if (!previsoes?.demonstracao) return null
  return `Modo demonstração: chuva de ${formatoData.format(new Date(previsoes.gerado_em))}`
}

export function normalizar(texto: string): string {
  return texto.normalize('NFD').replace(/\p{M}/gu, '').toLowerCase().trim()
}

export function buscarBairros(bairros: Bairro[], termo: string): Bairro[] {
  const alvo = normalizar(termo)
  if (!alvo) return []
  return bairros
    .filter((b) => normalizar(b.nome).includes(alvo))
    .sort(
      (a, b) =>
        Number(normalizar(b.nome).startsWith(alvo)) - Number(normalizar(a.nome).startsWith(alvo)),
    )
    .slice(0, 6)
}
