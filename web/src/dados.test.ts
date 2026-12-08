import { expect, test } from 'vitest'
import exemplo from '../../contracts/exemplo.geojson?raw'
import { avisoDemonstracao, conferirModo, estaAtual, nivelDe, pior, type Previsoes } from './dados'

const previsoes = JSON.parse(exemplo) as Previsoes
const gerado = Date.parse(previsoes.gerado_em)
const minutos = (n: number) => gerado + n * 60_000
const seguro = previsoes.features.find((f) => f.properties.nivel_3h === 'Seguro')!.properties

test('CTU-13 arquivo velho, ausente ou com data inválida não vale', () => {
  expect(estaAtual(previsoes, minutos(60))).toBe(true)
  expect(estaAtual(previsoes, minutos(61))).toBe(false)
  expect(estaAtual(previsoes, minutos(-10))).toBe(false)
  expect(estaAtual(null, gerado)).toBe(false)
  expect(estaAtual({ ...previsoes, gerado_em: 'x' }, gerado)).toBe(false)
})

test('CTU-13 área "Seguro" em arquivo velho vira "Dados indisponíveis"', () => {
  expect(nivelDe(seguro, 'nivel_3h', true)).toBe('Seguro')
  expect(nivelDe(seguro, 'nivel_3h', false)).toBe('Indisponivel')
  expect(nivelDe({ ...seguro, status: 'indisponivel' }, 'nivel_3h', true)).toBe('Indisponivel')
  expect(nivelDe({ ...seguro, nivel_3h: null }, 'nivel_3h', true)).toBe('Indisponivel')
})

test('grupo com área indisponível nunca aparece como seguro', () => {
  expect(pior(['Seguro', 'Indisponivel'])).toBe('Indisponivel')
  expect(pior(['Indisponivel', 'Perigo', 'Seguro'])).toBe('Perigo')
  expect(pior([])).toBe('Indisponivel')
})

test('modo demonstração vale mesmo antigo, mas sempre com a faixa da data', () => {
  const demo: Previsoes = { ...previsoes, gerado_em: '2022-01-09T18:00:00-03:00', demonstracao: true }
  expect(estaAtual(demo, gerado)).toBe(true)
  expect(avisoDemonstracao(demo)).toBe('Modo demonstração: chuva de 09/01/2022')
  expect(avisoDemonstracao(previsoes)).toBeNull()
  expect(estaAtual({ ...demo, demonstracao: undefined }, gerado)).toBe(false)
})

test('arquivo de um modo nunca é aceito no outro', () => {
  const demo: Previsoes = { ...previsoes, demonstracao: true }
  expect(conferirModo(previsoes, false)).toBe(previsoes)
  expect(conferirModo(demo, true)).toBe(demo)
  expect(() => conferirModo(demo, false)).toThrow()
  expect(() => conferirModo(previsoes, true)).toThrow()
})
