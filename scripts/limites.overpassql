[out:json][timeout:170];
area["IBGE:GEOCODIGO"="3106200"]["admin_level"="8"]->.bh;
(relation["IBGE:GEOCODIGO"="3106200"]["admin_level"="8"];
 relation(area.bh)["boundary"="administrative"]["admin_level"~"^(9|10|11)$"];
 nwr(area.bh)["place"~"^(suburb|neighbourhood|quarter)$"];
);
out geom;
