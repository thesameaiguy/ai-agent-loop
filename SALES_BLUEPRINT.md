# BLUEPRINT DE VENDAS — como transformar este código em um asset que vende

Este documento é a camada de negócio do asset. O código (`/ai-agent-loop`) é o
produto; aqui está como empacotar, posicionar, precificar e vender — sob marca,
sem aparecer.

---

## 1. Por que este asset, e não um e-book

O público-alvo é o **engenheiro de software migrando para engenheiro de IA**. A
dor mais aguda e pior resolvida dele não é "falta de informação" — é
**"meu portfólio não convence para uma vaga de IA"**. Cursos resolvem isso mal:
entregam aulas, não artefatos. Este asset entrega o que dói: um projeto rodável,
testado e bem arquitetado, que ele faz fork e coloca no GitHub para parecer
contratável amanhã.

O seu fosso: você sabe **como é o trabalho de IA de verdade** e sabe construir
bem — exatamente o que o comprador ainda não sabe. Um wrapper fino de API
qualquer um copia; um projeto que demonstra loop agêntico + reflexão + eval com
testes offline e tracking de custo, não.

---

## 2. O produto, em três níveis de preço

Mesma base de código, três pacotes. Isso captura quem quer barato e quem paga
mais, sem você construir três coisas.

| Tier | O que inclui | Faixa de preço sugerida |
|------|--------------|--------------------------|
| **Core** | O repositório como está: código, testes, README. | US$ 19–29 |
| **Pro** | Core + guia "como apresentar cada decisão na entrevista" + 5 perguntas de entrevista que este projeto te prepara para responder. | US$ 49–79 |
| **Career Pack** | Pro + 2 projetos adicionais (ex.: um pipeline de RAG e uma harness de avaliação de LLM-as-judge) + roteiro de como falar dos 3 no LinkedIn. | US$ 99–149 |

Precifique pelo **valor para o comprador** (uma vaga de IA paga muito mais que
US$ 149), não pelas suas horas. É mais fácil baixar preço depois do que subir.

---

## 3. Onde e como vender (anônimo para o público)

- **Plataforma:** Gumroad ou Lemon Squeezy. Elas cuidam do pagamento e da
  entrega automática. Você cria a conta com seus dados reais (o KYC inevitável,
  fica só entre você e a plataforma), mas o produto e o perfil público vão sob a
  **sua marca/pseudônimo**. O comprador paga e baixa sozinho — você não aparece.
- **Vitrine de prova:** suba o README (sem o código completo) ou um projeto
  "lite" gratuito no GitHub sob a marca. O repositório público funciona como
  amostra que leva ao produto pago. Em código, o produto fala por si — é o que
  compensa o anonimato (você não usa reputação pessoal, então a qualidade
  precisa falar mais alto).

---

## 4. Distribuição: levar os primeiros olhos

Vá aos lugares onde a dor mora (mesma pesquisa do passo 1 do plano):
r/cscareerquestions, r/learnmachinelearning, comunidades de Discord de ML,
threads no X sobre "transição para AI engineer".

Regra de ouro: **esses fóruns odeiam autopromoção crua.** O que funciona é
aparecer ajudando de verdade nas discussões sobre portfólio e entrevista de IA,
e mencionar o recurso quando for relevante. Conteúdo que puxa venda sem spammar:

- Um post curto: "Os 3 loops que toda vaga de AI engineer quer ver no seu
  código" — ensina de graça, e o projeto é a implementação de referência.
- Uma thread: "Por que seu portfólio de IA parece júnior (e o ajuste de
  arquitetura que muda isso)".

---

## 5. Itere com dados, não com achismo

As primeiras vendas (ou a ausência) dizem mais que qualquer plano:

- **Vendeu:** pergunte aos compradores o que mais os ajudaria. A resposta vira o
  próximo projeto do Career Pack — ou a evolução para uma **extensão/API de
  maior teto** (ex.: um serviço que roda evals de agentes), que foi o caminho de
  teto mais alto que discutimos.
- **Não vendeu:** provavelmente a dor escolhida não era forte o bastante, ou a
  vitrine não comunicou o valor. Reescreva o posicionamento antes de reescrever
  o código.

---

## 6. Checklist de lançamento (cabe em poucas semanas a 5h/sem)

- [ ] Validar a dor em 2–3 comunidades (ouvir, não vender) — semana 1
- [ ] Ajustar o README/posicionamento ao vocabulário que o público usa
- [ ] Criar a marca/pseudônimo e a página no Gumroad/Lemon Squeezy
- [ ] Definir os 3 tiers e preços
- [ ] Publicar a amostra (README ou projeto lite) no GitHub da marca
- [ ] Escrever 1 post de valor que leva ao produto
- [ ] Lançar para a primeira comunidade; coletar feedback; iterar
