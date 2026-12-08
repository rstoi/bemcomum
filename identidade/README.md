# Identidade visual

A identidade do Bem Comum comunica três atributos: **verificável**, **apartidária** e **acessível**. Ela é própria do projeto e independente de qualquer organização apoiadora.

<p><img src="logo-horizontal.svg" alt="Logo Bem Comum" width="360"></p>

## Conceito: abissal

O site e as peças usam um ambiente de oceano profundo: fundo que escurece com a profundidade da página e destaques em tons bioluminescentes. A luz própria do abismo comunica o atributo central do projeto: informação que fica visível por iniciativa de quem a publica, em um ambiente onde nada mais ilumina.

A geometria segue a tradição de M. C. Escher, com desenhos próprios do projeto: tesselação de blocos isométricos, figura reversível e padrões que se dissolvem no fundo. Nenhuma obra de Escher é reproduzida.

## Símbolo

Um bloco isométrico de três faces. A figura é reversível: pode ser lida como cubo saliente ou como canto côncavo, conforme o ponto de vista. Representa o mesmo fato visto pelo representante e pelos representados. O traço âmbar sobre a face superior marca o compromisso conferido.

<p><img src="marca.svg" alt="Símbolo Bem Comum" width="96"></p>

| Arquivo | Uso |
| --- | --- |
| [marca.svg](marca.svg) | Símbolo isolado: ícone, favicon, avatar de redes |
| [logo-horizontal.svg](logo-horizontal.svg) | Assinatura principal: site, documentos, apresentações |
| [selo-modelo.svg](selo-modelo.svg) | Modelo do selo anual (uso regido pelo [regulamento](../especificacoes/regulamento-uso-selo.md)) |

Área de proteção: no mínimo a altura do traço de verificação em todos os lados. Tamanho mínimo do símbolo: 24 px na tela, 8 mm no impresso. Não alterar cores, proporções nem combinar o símbolo com marcas partidárias.

## Cores

A paleta evita as combinações associadas a partidos e campanhas no Brasil (vermelho, azul-e-amarelo, verde-e-amarelo nacional, laranja). O fundo é azul-abissal quase negro; a cor principal é o ciano bioluminescente.

| Nome | Hex | Uso |
| --- | --- | --- |
| Abismo | `#050B14` | Fundo principal |
| Fossa | `#03070D` | Base do gradiente de profundidade, rodapé |
| Crepúsculo | `#0D2338` | Topo do gradiente, destaque de cartões |
| Corrente | `#0A1626` | Fundos secundários, tabelas |
| Linha | `#1B2D44` | Bordas e divisores |
| Bioluz | `#3FE0C5` | Cor principal: links, botões, títulos de destaque |
| Bioluz Clara | `#7FF5E0` | Face superior do símbolo, estados de foco e hover |
| Água-viva | `#17A9AE` | Face lateral do símbolo, gradientes, gráficos |
| Profundo | `#0E6E7A` | Face sombreada do símbolo |
| Espuma | `#E6EEF6` | Texto e títulos |
| Névoa | `#9FB2C6` | Texto secundário |
| Lanterna | `#FFB86B` | Somente verificação, foco e avisos |

Contraste: Espuma sobre Abismo (17:1), Névoa sobre Corrente (8:1) e texto `#03121A` sobre Bioluz (11,5:1) atendem WCAG 2.2 AA com folga. A Lanterna não é usada para texto corrido.

## Elementos gráficos

| Elemento | Onde aparece | Regra |
| --- | --- | --- |
| Tesselação de blocos | Fundo de todas as páginas, capa e selo | Opacidade de 3 % a 16 %; nunca atrás de texto sem véu escuro |
| Gradiente de profundidade | Fundo da página | Escurece de `#0B2238` no topo a `#03070D` no fim |
| Neve marinha | Partículas no fundo | Movimento lento; desligado com movimento reduzido |
| Marcador hexagonal | Antes de cada título de seção | Mesmas três faces do símbolo |
| Brilho | Botões e símbolo | Halo ciano suave; nunca em texto |

## Tipografia

| Família | Uso | Licença |
| --- | --- | --- |
| Sora | Títulos, marca, números de destaque | SIL Open Font License 1.1 |
| Inter | Texto corrido, tabelas, interface | SIL Open Font License 1.1 |

As fontes são servidas pelo próprio site (pasta `fontes/`), sem chamadas a terceiros, em coerência com a política de privacidade do projeto. Tamanhos usam escala fluida (`clamp`) que se ajusta da tela do celular ao monitor.

## Princípios de interface

- **Uma ação clara por tela.** Botões preenchidos para a ação principal, contornados para a secundária.
- **Linguagem simples primeiro.** Páginas por público explicam; documentos técnicos detalham.
- **Prova a um clique.** Todo número leva à evidência.
- **Acessível por padrão.** Alvos de toque de 44 px, foco visível, navegação por teclado, tema único de alto contraste, movimento reduzido respeitado.
- **Sem rastreamento.** Nenhum script, nenhuma fonte ou recurso de terceiros.
