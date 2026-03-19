# 🎖️ Members Image Generator

O **Members Image Generator** é uma ferramenta de automação construída em **Python** voltada para criadores de conteúdo (especialmente YouTubers e streamers). Ele processa listas de membros da comunidade/canal (a partir de arquivos CSV) e gera dinamicamente uma imagem em alta resolução (4K - 3840x2160) com um *layout premium e estético* inspirado em uma janela de terminal de desenvolvedor.

Esta imagem final (`members_final.jpg`) é ideal para ser usada como tela de encerramento em vídeos do YouTube, reconhecendo e agradecendo publicamente os apoiadores (Mecenas, Adeptos, ou outro nível de tier).

## ✨ Principais Funcionalidades

- **Tema "Hacker/Terminal" Premium**: A imagem é arquitetada com um fundo de terminal autêntico (inspirado no StreamElements), com bordas arredondadas, painel de botões macOS (vermelho, amarelo, verde) e sombra difusa (*blur shadow*) para criar profundidade e contraste em resoluções 4K.
- **Suporte a Emotes e Emojis Nativos**: Processa corretamente fontes e emojis complexos que muitas vezes quebram renderizadores comuns. Suporta *skin tones* (modificadores de tom de pele) e *regional indicators* (bandeiras) nos nomes dos membros.
- **Cálculo Automático de Badges (Emblemas)**: Cruza a data de assinatura de cada membro com o momento atual para calcular quantos meses de apoio a pessoa tem, associando-a matematicamente a uma das 12 "badges" evolutivas (`book1.png` a `book12.png`).
- **Layout Inteligente e Responsivo**: Ao invés de posições fixas curadas à mão (hardcoded), o script calcula dinamicamente colunas e tamanhos de fonte a depender do número total de membros. Ele tenta maximizar o tamanho da fonte (`IDEAL_FONT_SIZE`) para legibilidade, recuando dinamicamente e usando truncamento inteligente de nomes com sufixo `...` caso necessário.
- **Fusão de Múltiplas Fontes**: Junta os membros vindos do YouTube (`membros_old.csv`) com membros externos apoiadores (`external_members.csv`).
- **Execução Descomplicada (Mac/Linux)**: Vem com um atalho nativo macOS (`GenerateMembersImage.command`) contendo um shell script envelopado que ativa o ambiente virtual automaticamente (`.venv`) e renderiza a imagem com duplo-clique no Finder, reduzindo a fricção no workflow do editor de vídeo.

---

## 🏗 Estrutura do Projeto e Instalação

```text
Members/
├── generate_image.py             # Script principal de processamento e desenho.
├── GenerateMembersImage.command  # Executável para Mac (bash script) para rodar o app.
├── membros_old.csv               # CSV exportado do YouTube Studio com membros.
├── external_members.csv          # CSV para adicionar membros fora da plataforma.
├── book[1-12].png                # Ícones das badges baseadas em lealdade (1 a 12 meses+).
├── Montserrat-Bold.ttf           # Fonte primária para fallback.
└── .venv/                        # Ambiente virtual Python com as dependências isoladas.
```

### Tecnologias e Bibliotecas
O script processa e compõe imagens puramente através do código, utilizando:
- **Pillow (PIL)**: Para operações sofisticadas em canvas de imagem, blur filters, composição RGBA (transparências em imagens e fontes).
- **Pandas**: Para leitura, limpeza e concatenação das tabelas CSV da plataforma de vídeos.
- **Dateutil**: Para parse robusto dos variados formatos de data do YouTube (*last update timestamp*) a fim de calcular a "idade" da assinatura.

---

## 🚀 Como Utilizar (Workflow de Edição)

O processo de atualização semanal/mensal de membros é extremamente fácil:

1. **Atualize as Listas de Membros**:
   - Vá no painel do YouTube Studio e baixe o relatório atualizado de Membros como arquivo CSV, renomeando-o para `membros_old.csv` na raiz do projeto.
   - Caso possua padroninhos de fora do YouTube, atualize manualmente as linhas de `external_members.csv`.
2. **Gere a Nova Tela**:
   - Dê um clique duplo em `GenerateMembersImage.command`.
   - O script rodará no terminal, identificará todos os novos nomes, calculará o nível de fidelidade (meses) e agrupará os apoiadores Superiores (Mecenato) das listas base (Adeptos).
3. **Pegue a Imagem**:
   - Ao final (demora frações de segundo), o arquivo `members_final.jpg` será atualizado/sobre-escrito;
   - A imagem será automaticamente aberta para sua pré-visualização na tela nativa do Mac. Bastando agora jogar o JPG de qualidade 95% direto na *timeline* do Premiere/DaVinci.

---

## 🛠 Mecânicas Técnicas (Under the Hood)

Algumas partes complexas que tornam a visualização deste projeto singular:
- **Hierarquia Visual**: Apoiadores de níveis superiores (ex: "Mecenato", level 2) têm a fonte sutilmente maior e recebem a cor verde "hacker" neon (`COLOR_CMD = "#39FF14"`), o que os destaca natural e imponentemente sobre os membros base cinzas (`TERM_FG`).
- **Resolução Exponencial do Unicode**: Renderizar texto é fácil. Renderizar símbolos exatos exige parsing por Code Point e Regex de blocos variados do Unicode. O método `split_text_with_emoji` resolve a quebra da concatenação nativa do PIL, garantindo o distanciamento exato e alinhamento do eixo-Y do texto VS emojis da fonte *Apple Color Emoji*.
