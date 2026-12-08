export function Sobre() {
  return (
    <main className="sobre">
      <h2>Sobre o modelo</h2>
      <p>
        <strong>Esta é uma demonstração.</strong> O risco é calculado por um baseline de regras
        fixas, não por inteligência artificial. O modelo de IA previsto no projeto precisa aprender
        com ocorrências passadas de alagamento, com data, hora e local. Não encontramos esses dados
        disponíveis publicamente.
      </p>

      <h3>Como funciona</h3>
      <ol>
        <li>A cidade é dividida em áreas de 500 m.</li>
        <li>A cada 30 minutos, o sistema consulta a chuva recente e a prevista para 3 horas.</li>
        <li>
          As regras combinam essa chuva com a acumulada em 24h e 72h e com o terreno: distância a
          cursos d'água, declividade e altura em relação ao entorno.
        </li>
        <li>O índice resultante vira Seguro, Atenção ou Perigo conforme limiares configuráveis.</li>
      </ol>

      <h3>Dados usados</h3>
      <ul>
        <li>
          Chuva: <a href="https://open-meteo.com/">Open-Meteo</a> (CC BY 4.0), modelo ECMWF IFS
        </li>
        <li>
          Bairros, regionais e cursos d'água: ©{' '}
          <a href="https://www.openstreetmap.org/copyright">colaboradores do OpenStreetMap</a> (ODbL)
        </li>
        <li>Relevo: Copernicus DEM GLO-30</li>
      </ul>

      <h3>Métricas</h3>
      <p>
        Não há. Sem ocorrências reais para comparar, não sabemos quantos alagamentos as regras
        acertam ou deixam passar, nem se erram mais em alguma regional.
      </p>

      <h3>Limitações</h3>
      <ul>
        <li>
          A chuva das últimas horas é estimada por um modelo meteorológico, não medida por
          pluviômetros.
        </li>
        <li>
          Cada ponto de chuva cobre cerca de 9 km. Temporais fortes e localizados podem passar
          despercebidos.
        </li>
        <li>As regras e os limiares não foram calibrados.</li>
        <li>Bueiros, galerias e obras de drenagem não entram na conta.</li>
        <li>"Seguro" significa risco estimado baixo, não ausência de risco.</li>
      </ul>

      <h3>Privacidade</h3>
      <p>
        Sem cadastro, sem cookies e sem uso da sua localização. As imagens do mapa vêm dos
        servidores do OpenStreetMap.
      </p>
      <p>
        <a href="#/">Voltar ao mapa</a>
      </p>
    </main>
  )
}
