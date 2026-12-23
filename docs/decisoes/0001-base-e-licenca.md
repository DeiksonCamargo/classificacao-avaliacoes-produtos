# 0001: base RePro, tratada como uso não comercial

**Contexto.** O B2W-Reviews01 traz a nota de 1 a 5, não o sentimento. O RePro é um recorte de
10 mil avaliações dele com o sentimento marcado por pessoas. Há registros divergentes sobre a
licença (CC BY-NC-SA 4.0 e CC BY 4.0).

**Decisão.** Usar o RePro e seguir a licença mais restritiva, CC BY-NC-SA 4.0. Só título, texto e
sentimento são lidos. A base é baixada por `dados/baixar.py`, numa versão fixa.

**Consequência.** O projeto é de estudo, sem uso comercial. Nenhum texto e nenhum modelo treinado
são publicados. Textos repetidos são removidos antes da divisão.
