import L from 'leaflet'
import 'leaflet/dist/leaflet.css'
import { useEffect, useRef } from 'react'
import { APARENCIA, nivelDe, pior, type Area, type Nivel, type Previsoes } from './dados'

const LIMITES_BH = L.latLngBounds([-20.06, -44.064], [-19.776, -43.857])
// A partir deste zoom uma área de 500 m comporta ícone e rótulo próprios.
const ZOOM_AREAS = 14

function etiqueta(nivel: Nivel, titulo = ''): L.DivIcon {
  const { icone, rotulo } = APARENCIA[nivel]
  const curto = nivel === 'Indisponivel' ? 'Sem dados' : rotulo
  return L.divIcon({
    className: 'etiqueta-mapa',
    iconSize: [0, 0],
    html: `<span class="etiqueta ${nivel}${titulo ? ' regional' : ''}">${
      titulo ? `<small>${titulo}</small>` : ''
    }<b><i aria-hidden="true">${icone}</i>${titulo ? ' ' : '<br>'}${curto}</b></span>`,
  })
}

interface Props {
  previsoes: Previsoes | null
  atual: boolean
  selecao: string[]
  centro: [number, number] | null
  aoSelecionar: (area: Area) => void
}

export function Mapa({ previsoes, atual, selecao, centro, aoSelecionar }: Props) {
  const elemento = useRef<HTMLDivElement>(null)
  const mapa = useRef<L.Map | null>(null)
  const selecionar = useRef(aoSelecionar)
  selecionar.current = aoSelecionar

  useEffect(() => {
    const m = L.map(elemento.current!, {
      preferCanvas: true,
      minZoom: 10,
      zoomSnap: 0.5,
      maxBounds: LIMITES_BH.pad(0.5),
      zoomControl: false,
    }).fitBounds(LIMITES_BH)
    // Abaixo de 11 os rótulos das regionais se sobrepõem em telas pequenas.
    if (m.getZoom() < 11) m.setZoom(11, { animate: false })
    L.control.zoom({ position: 'topright', zoomInTitle: 'Aproximar', zoomOutTitle: 'Afastar' }).addTo(m)
    L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
      maxZoom: 18,
      attribution:
        '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> | Chuva: <a href="https://open-meteo.com/">Open-Meteo</a> | Limites: PBH',
    }).addTo(m)
    const observador = new ResizeObserver(() => m.invalidateSize())
    observador.observe(elemento.current!)
    mapa.current = m
    return () => {
      observador.disconnect()
      m.remove()
    }
  }, [])

  useEffect(() => {
    const m = mapa.current
    if (!m || !previsoes) return
    const areas = L.geoJSON(previsoes, {
      style: (f) => {
        const area = f as Area
        const marcada = selecao.includes(area.properties.area_id)
        return {
          fillColor: APARENCIA[nivelDe(area.properties, 'nivel_3h', atual)].cor,
          fillOpacity: marcada ? 0.6 : 0.35,
          color: marcada ? '#0b2530' : '#ffffff',
          weight: marcada ? 2.5 : 0.5,
        }
      },
      onEachFeature: (f, camada) => camada.on('click', () => selecionar.current(f as Area)),
    }).addTo(m)
    areas.eachLayer((c) => {
      const { area_id } = ((c as L.Polygon).feature as Area).properties
      if (selecao.includes(area_id)) (c as L.Polygon).bringToFront()
    })

    const regionais = new Map<string, { limites: L.LatLngBounds; niveis: Nivel[] }>()
    areas.eachLayer((c) => {
      const poligono = c as L.Polygon
      const { properties } = poligono.feature as Area
      const grupo = regionais.get(properties.regional) ?? {
        limites: L.latLngBounds([]),
        niveis: [],
      }
      grupo.limites.extend(poligono.getBounds())
      grupo.niveis.push(nivelDe(properties, 'nivel_3h', atual))
      regionais.set(properties.regional, grupo)
    })

    const etiquetas = L.layerGroup().addTo(m)
    const desenharEtiquetas = () => {
      etiquetas.clearLayers()
      const opcoes = { interactive: false, keyboard: false }
      if (m.getZoom() < ZOOM_AREAS) {
        for (const [nome, { limites, niveis }] of regionais) {
          L.marker(limites.getCenter(), { ...opcoes, icon: etiqueta(pior(niveis), nome) }).addTo(
            etiquetas,
          )
        }
        return
      }
      const visivel = m.getBounds()
      areas.eachLayer((c) => {
        const poligono = c as L.Polygon
        const centroArea = poligono.getBounds().getCenter()
        if (!visivel.contains(centroArea)) return
        const nivel = nivelDe((poligono.feature as Area).properties, 'nivel_3h', atual)
        L.marker(centroArea, { ...opcoes, icon: etiqueta(nivel) }).addTo(etiquetas)
      })
    }
    desenharEtiquetas()
    m.on('moveend', desenharEtiquetas)
    return () => {
      m.off('moveend', desenharEtiquetas)
      etiquetas.remove()
      areas.remove()
    }
  }, [previsoes, atual, selecao])

  useEffect(() => {
    if (centro) mapa.current?.setView(centro, ZOOM_AREAS)
  }, [centro])

  return <div ref={elemento} className="mapa" role="region" aria-label="Mapa de risco de Belo Horizonte" />
}
