UNIVERSIDADE ESTADUAL DO MARANHÃO  
CENTRO DE CIÊNCIAS TECNOLÓGICAS  
ENGENHARIA DA COMPUTAÇÃO

GABRIEL SILVA AIRES  
GABRIEL SILVA MONTEIRO  
JOÃO GABRIEL SANTOS PACHECO  
PATRICK MELO ALBUQUERQUE  
SERGIO MURILO DE ANDRADE CASTELHANO FILHO  
SUAMI GOMES SANTOS

**JOGO DA MEMÓRIA GENIUS DIGITAL:** Relatório do Projeto de Eletrônica Digital.

São Luís \- MA  
2025  
GABRIEL SILVA AIRES  
GABRIEL SILVA MONTEIRO  
JOÃO GABRIEL SANTOS PACHECO  
PATRICK MELO ALBUQUERQUE  
SERGIO MURILO DE ANDRADE CASTELHANO FILHO  
SUAMI GOMES SANTOS

**JOGO DA MEMÓRIA GENIUS DIGITAL:** Relatório do Projeto de Eletrônica Digital.

Projeto apresentado à Universidade Estadual do Maranhão \- UEMA, para obtenção da segunda nota na disciplina de Eletrônica Digital, turno noturno.

São Luís \- MA  
2025  
**SUMÁRIO**

**[1 INTRODUÇÃO	4](#1-introdução)**

[**2 DESCRIÇÃO DOS COMPONENTES E FUNCIONAMENTO GERAL	5**](#2-descrição-dos-componentes-e-funcionamento-geral)

[2.1 GERAÇÃO DE ENDEREÇOS E SEQUÊNCIA	5](#2.1-geração-de-endereços-e-sequência)

[2.2 ARMAZENAMENTO DE DADOS E SELEÇÃO DE MODO	6](#2.2-armazenamento-de-dados-e-seleção-de-modo)

[2.3 DECODIFICAÇÃO VISUAL E INTERFACE DE SAÍDA	8](#2.3-decodificação-visual-e-interface-de-saída)

[2.4 COMPARAÇÃO DE MAGNITUDE E LÓGICA DE ERRO	9](#2.4-comparação-de-magnitude-e-lógica-de-erro)

[**3 CIRCUITO DIGITAL COMPLETO	10**](#3-circuito-digital-completo)

[**4 LISTA DE COMPONENTES E ESTIMATIVA DE CUSTO	11**](#4-lista-de-componentes-e-estimativa-de-custo)

[5 TESTES, VALIDAÇÃO E PRINTS DO FUNCIONAMENTO	12](#5-testes,-validação-e-prints-do-funcionamento)

[6 CONCLUSÃO	12](#6-conclusão)

[**REFERÊNCIAS	13**](#referências)

**RESUMO**

Este relatório apresenta o projeto lógico e a validação funcional de um sistema digital, configurado como um Jogo da Memória Eletrônico (Genius). O objetivo principal do trabalho consiste no desenvolvimento do mesmo utilizando estritamente eletrônica digital discreta, sem o emprego de microcontroladores ou sistemas programáveis. Nesta etapa do projeto, a metodologia concentrou-se na modelagem e simulação computacional através do software Proteus. Os resultados obtidos na simulação comprovam a eficácia da lógica desenvolvida, validando os estados de geração de sequência, interação com o usuário e detecção de erros. Complementarmente, apresenta-se o levantamento de custos e uma breve especificação técnica dos componentes, fornecendo a base necessária para a futura implementação física do protótipo.

**Palavras-chave:** Eletrônica digital; Genius; Jogo da memória.

***ABSTRACT***

*This report presents the logic design and functional validation of a digital system configured as an Electronic Memory Game (Genius). The main objective of this work consists of its development using strictly discrete digital electronics, without the use of microcontrollers or programmable systems. At this stage of the project, the methodology focused on computational modeling and simulation using Proteus software. The simulation results confirm the efficacy of the developed logic, validating the states of sequence generation, user interaction, and error detection. Additionally, a cost analysis and a brief technical specification of the components are presented, providing the necessary basis for the future physical implementation of the prototype.*

***Keywords:** Digital electronics; Genius; Memory game.*

# **1 INTRODUÇÃO** {#1-introdução}

Este relatório apresenta o desenvolvimento e a implementação de um sistema digital sequencial interativo, configurado como um Jogo da Memória Eletrônico, inspirado no clássico brinquedo "Genius" (ou Simon). O projeto foi desenvolvido inteiramente sem o auxílio de microcontroladores ou processadores programáveis, como assim foi proposto como desafio principal para a atividade. Essa abordagem visa demonstrar a aplicação prática dos fundamentos de Eletrônica Digital, exigindo o domínio sobre a manipulação de sinais binários, temporização e tabelas verdade.  
O objetivo principal do sistema é gerar uma sequência pseudo-aleatória de sinais visuais (representados por LEDs de cores distintas) que deve ser memorizada e replicada pelo usuário através de uma interface de botões (*push-buttons*). O circuito atua como uma máquina de estados finitos, onde o avanço para o próximo nível depende exclusivamente da validação correta da sequência inserida. Além do aspecto lúdico, o projeto tem como objetivo acadêmico a integração de diversos blocos lógicos funcionais, tais como contadores binários, multiplexadores, registradores de memória e comparadores.  
Na prática, será demonstrado o funcionamento do circuito, operado por um sinal de clock. O sistema é capaz de armazenar a sequência correta em uma memória volátil, exibir essa sequência ao jogador e, em tempo real, comparar a entrada do usuário com o dado armazenado. O comportamento do sistema prevê duas situações finais: a validação positiva (avanço do contador de níveis) ou a detecção de erro (acionamento do estado de Game Over e reset do sistema), evidenciando a precisão da lógica combinacional implementada.

# **2 DESCRIÇÃO DOS COMPONENTES E FUNCIONAMENTO GERAL** {#2-descrição-dos-componentes-e-funcionamento-geral}

Esta seção detalha a lógica e o princípio operacional do sistema desenvolvido. O funcionamento do circuito é fundamentado em uma estrutura síncrona, governada por sinais de clock, e organiza-se em blocos funcionais que interagem para controlar o fluxo de estados do jogo. A seguir, descreve-se a atuação específica de cada estágio, abrangendo desde a geração de endereços e armazenamento da sequência até a lógica combinacional responsável pela comparação de dados e validação das jogadas.

## **2.1 GERAÇÃO DE ENDEREÇOS E SEQUÊNCIA** {#2.1-geração-de-endereços-e-sequência}

A base de funcionamento de todo o sistema síncrono reside na geração de uma base de tempo (clock) e na manipulação subsequente desses pulsos para criar estados lógicos distintos. Neste projeto, a responsabilidade de sequenciamento e geração de dados pseudo-aleatórios recai sobre o componente 74HC4040.  
O 74HC4040 é um contador binário de 12 estágios do tipo Ripple Counter (Contador de Oscilação/Assíncrono), pertencente à família lógica *High-Speed* CMOS. Internamente, ele é constituído por uma cadeia de flip-flops do tipo T (Toggle). A cada borda de descida do sinal de clock na entrada, o primeiro estágio inverte seu estado, e esse sinal propaga-se para os estágios subsequentes, realizando uma divisão de frequência sucessiva. Isso resulta em uma contagem binária que vai de 0 a 4095 estados possíveis.  
No contexto do projeto, o 74HC4040 desempenha um papel duplo crucial, sendo o primeiro a geração de dados pseudo-aleatórios. O contador opera continuamente, alimentado por um sinal de clock de frequência fixa. Como o ciclo de contagem ocorre em uma velocidade muito superior à capacidade de reação humana, o valor binário presente nas saídas Q0, Q1, etc., em um dado instante é imprevisível para o usuário. Assim, o componente atua como um gerador de números pseudo-aleatórios; o valor presente nas saídas no momento em que o comando de "gravação" é acionado determinará qual cor será armazenada na sequência.  
A segunda função fundamental do 74HC4040 no projeto é o endereçamento de sequência. Além de gerar os dados que definem as cores, as saídas do contador servem como barramento de endereços. Elas fornecem os bits necessários para os estágios seguintes (memória e multiplexação), garantindo que, a cada pulso de clock validado, o sistema transita para o próximo passo lógico do jogo, permitindo a progressão dos níveis.

## **2.2 ARMAZENAMENTO DE DADOS E SELEÇÃO DE MODO** {#2.2-armazenamento-de-dados-e-seleção-de-modo}

Uma vez gerados os endereços e os dados pseudo-aleatórios, o sistema necessita de um estágio capaz de reter essa informação temporariamente para posterior comparação. Para esta função de memória volátil, utiliza-se o circuito integrado 74HC574. Complementarmente, para gerenciar o fluxo de dados entre o que foi gravado e o que está sendo inserido pelo usuário em tempo real, emprega-se o multiplexador 74HC153.  
O 74HC574 é um Octal D-Type Flip-Flop (Flip-Flop tipo D de 8 bits) com acionamento por borda de subida (positive edge-triggered) e saídas 3-State. Diferente de um latch transparente comum, este componente atualiza suas saídas apenas na transição do sinal de clock (CP). Internamente, ele possui oito flip-flops independentes que compartilham um sinal de controle comum, permitindo o armazenamento paralelo de um byte inteiro de informação. Suas saídas possuem alta capacidade de corrente, adequadas para acionar barramentos sem a necessidade de drivers externos.  
No projeto, o 74HC574 atua como o registrador da "sequência correta". Suas entradas de dados (D0-D7) estão conectadas ao barramento do contador. A lógica de controle do jogo gera um pulso na entrada de clock (CP) do componente no momento exato em que uma nova etapa é iniciada. Ao receber a borda de subida desse pulso, o 74HC574 "fotografa" o estado atual do contador e o retém em suas saídas (Q0-Q7). Esse valor armazenado torna-se a referência fixa (a cor que o jogador deve acertar) até que o sistema seja resetado ou avance para o próximo nível.  
Para arbitrar a leitura desses dados, utiliza-se o 74HC153, um Multiplexador Duplo de 4 Entradas (Dual 4-Input Multiplexer). Um multiplexador funciona digitalmente como uma chave seletora de alta velocidade: baseando-se no código binário aplicado em suas entradas de seleção (S0 e S1), ele direciona o sinal de uma das quatro fontes de entrada para uma única saída. Ele permite que múltiplos sinais compartilhem uma única linha de transmissão ou, neste caso, um único estágio de processamento posterior.  
A aplicação do 74HC153 neste circuito é vital para alternar entre os estados de "Exibição" e "Resposta". O componente recebe em seus canais de entrada dois tipos de informações distintas: os dados provenientes da memória (a sequência gravada pelo computador) e os sinais provenientes dos botões (a tentativa do jogador), que serão tratados nas seções seguintes deste relatório. Através das linhas de seleção, a lógica de controle decide qual informação será encaminhada para o estágio seguinte com o comparador e display da sequência de leds. Isso garante que o sistema possa, em um momento, mostrar ao jogador qual cor ele deve memorizar e, no momento seguinte, validar a entrada que o jogador acabou de realizar.

## **2.3 DECODIFICAÇÃO VISUAL E INTERFACE DE SAÍDA** {#2.3-decodificação-visual-e-interface-de-saída}

Após o estágio de multiplexação, o sistema possui em suas linhas de dados um código binário de 2 bits que representa a jogada atual, seja ela proveniente da memória (sequência a ser memorizada) ou da interação direta do usuário. No entanto, para que essa informação lógica seja compreensível ao jogador, é necessária a conversão desses níveis de tensão em cores distintas. Esta função é desempenhada pelo circuito integrado 74HC139 e pelo conjunto de LEDs de sinalização.  
O 74HC139 é um Decodificador/Demultiplexador duplo de 2 para 4 linhas (Dual 2-to-4 Line Decoder). Sua arquitetura lógica permite receber um valor binário em suas duas entradas de seleção (A e B) e ativar, em resposta, uma única saída correspondente entre as quatro possíveis (Y0 a Y3). Uma característica fundamental deste componente é que suas saídas são do tipo "Ativa em Nível Baixo" (*Active Low*). Isso significa que a saída selecionada vai para o nível lógico 0, enquanto todas as outras permanecem em nível lógico 1\.  
O mapeamento entre os sinais binários provenientes do multiplexador e a resposta visual do sistema segue rigorosamente a tabela verdade do decodificador. A relação lógica de acionamento dos LEDs é apresentada na Tabela 1:

**Tabela 1 \-** Lógica de Decodificação e Acionamento dos LEDs

| Entrada A (Bit 0\) | Entrada B (Bit 1\) | Saída Ativa (Nível Baixo) | LED Acionado |
| :---: | :---: | :---: | :---: |
| 0 | 0 | Y0 | Vermelho |
| 1 | 0 | Y1 | Verde |
| 0 | 1 | Y2 | Azul |
| 1 | 1 | Y3 | Amarelo |

Fonte: Autores, 2025\.

Como demonstrado na tabela, o acionamento dos LEDs ocorre por lógica negativa. Devido à configuração Active Low das saídas do 74HC139, o nível lógico 0 (GND) na saída selecionada cria a diferença de potencial necessária em relação ao VCC (5V) para polarizar o LED diretamente, permitindo a circulação de corrente e a emissão de luz. As demais saídas, permanecendo em nível lógico 1, não geram diferença de potencial sobre os LEDs correspondentes, mantendo-os apagados. Este arranjo garante que apenas uma cor seja exibida por vez, eliminando a ambiguidade visual para o jogador.

## **2.4 COMPARAÇÃO DE MAGNITUDE E LÓGICA DE ERRO** {#2.4-comparação-de-magnitude-e-lógica-de-erro}

A validação do jogo ocorre em duas camadas simultâneas: a verificação do progresso da sequência (se a exibição atingiu o limite do nível atual) e a verificação da precisão da resposta do usuário (se o botão pressionado corresponde à cor memorizada). Para processar essas variáveis, o circuito utiliza um comparador de magnitude aritmética (74HC85), uma matriz de codificação de entradas e um arranjo de portas lógicas exclusivas (74HC86).  
Para o controle de fluxo do jogo, emprega-se o 74HC85, um comparador de magnitude de 4 bits. Este componente realiza operações aritméticas em tempo real entre duas entradas binárias (A e B), determinando se A \> B, A \< B ou A \= B. No contexto do projeto, o comparador monitora a relação entre o endereço atual da sequência, gerado pelo contador 74HC4040 na entrada A, e o nível atual, armazenado pelo contador 4520 na entrada B. Enquanto o endereço for menor que o nível, o sistema entende que a sequência ainda está sendo reproduzida. No momento em que a contagem de endereços se iguala ao nível, ou seja, A \= B, o comparador sinaliza o fim da demonstração, e libera a interação do jogador, garantindo que o nível aumente progressivamente a cada rodada vencida.  
Paralelamente ao controle de fluxo, ocorre a validação da resposta do usuário, executada pelo bloco "Detector de Erros". Antes que a comparação possa ocorrer, a entrada física dos botões precisa ser traduzida para a linguagem da máquina. Para isso, utiliza-se uma matriz de codificação passiva formada pelos diodos D1 a D8. Este arranjo converte o acionamento mecânico de qualquer um dos quatro botões em um código binário de 2 bits correspondente nas linhas de dados, permitindo que a entrada manual seja processada pelos circuitos lógicos subsequentes.  
A verificação propriamente dita é realizada pelo circuito integrado 74HC86, composto por portas XOR. Estas portas comparam, bit a bit, o código da cor correta proveniente da memória (via multiplexador) com o código gerado pelo botão pressionado. A lógica de decisão segue a Tabela 2 abaixo:

**Tabela 2 \-** Lógica de Validação de Jogada (XOR)

| Bit da Memória (A) | Bit do Botão (B) | Saída XOR (Erro) | Interpretação |
| :---: | :---: | :---: | :---: |
| 0 | 0 | 0 | Acerto (Iguais) |
| 0 | 1 | 1 | **ERRO** |
| 1 | 0 | 1 | **ERRO** |
| 1 | 1 | 0 | Acerto (Iguais) |

Fonte: Autores, 2025\.

Conforme demonstrado, a saída das portas XOR assume nível lógico alto sempre que houver divergência entre a memória e o botão. Esses sinais de erro individuais são coletados e somados por um arranjo de portas lógicas OR e AND subsequentes. A presença de nível alto na saída deste estágio final confirma o erro do jogador, gerando um pulso representado no diagrama por “Game Over”, que reseta o ponteiro e o nível, impedindo o avanço para o próximo nível até que uma nova partida seja iniciada.

# **3 CIRCUITO DIGITAL COMPLETO** {#3-circuito-digital-completo}

O esquemático completo do sistema, desenvolvido e validado no ambiente de simulação Proteus, é apresentado na Figura 1\. Visando maximizar a clareza visual e facilitar a análise técnica dos subsistemas, a representação gráfica adotou uma metodologia de organização por blocos lógicos funcionais, agrupando componentes correlatos (geração, memória, controle e exibição) em áreas distintas do diagrama.  
Adicionalmente, optou-se pela substituição de conexões cabeadas extensas pelo uso de net labels (etiquetas de rede). Esta técnica de documentação garante a continuidade elétrica dos sinais através da associação nominal dos pinos, eliminando o excesso de linhas cruzadas que poderiam comprometer a legibilidade do diagrama. Dessa forma, pontos identificados com o mesmo nome (ex: MUX\_A, CLK, BIT 0\) devem ser interpretados como eletricamente conectados, permitindo uma visualização "limpa" do fluxo de dados.  
\[INSERIR AQUI A IMAGEM EXPORTADA DO PROTEUS EM ALTA RESOLUÇÃO\]   
Figura 1: Esquemático completo do Jogo da Memória Digital (Genius)  
A validação funcional deste diagrama através será vista nas seções seguintes através de simulações que confirmam a integridade da lógica combinacional e sequencial proposta. Consequentemente, este esquemático servirá como a referência técnica para a etapa subsequente do projeto: a implementação física do protótipo (Nota 3).

# **4 LISTA DE COMPONENTES E ESTIMATIVA DE CUSTO** {#4-lista-de-componentes-e-estimativa-de-custo}

Visando a preparação para a etapa subsequente do projeto (implementação física do protótipo), foi realizado o levantamento quantitativo de todos os componentes necessários para a montagem do circuito validado. A especificação técnica dos itens priorizou a utilização de componentes da família 74HC e CD4000 em encapsulamento DIP (Dual In-line Package), facilitando a montagem em matriz de contatos (protoboard) e garantindo a compatibilidade com os níveis de tensão padrão (5V).

**Tabela 3 \-** Lista de Materiais e Custos Individuais

| Qtd. | Componente | Descrição / Função | Valor Unit. (R$) | Valor Total (R$) |
| :---: | :---: | :---: | :---: | :---: |
| 1 | **74HC574** | CI Memória (Octal D-Type Flip-Flop) | 7,80 | 7,80 |
| 1 | **74HC85** | CI Comparador de Magnitude 4-bit | 4,93 | 4,93 |
| 1 | **74HC86** | CI Porta Lógica XOR (Quad 2-Input) | 3,90 | 3,90 |
| 1 | **74HC153** | CI Multiplexador (Dual 4-Input) | 2,89 | 2,89 |
| 1 | **74HC08** | CI Porta Lógica AND (Quad 2-Input) | 2,29 | 2,29 |
| 1 | **74HC14** | CI Inversor Schmitt Trigger (Hex) | 1,89 | 1,89 |
| 1 | **CD4520** | CI Contador Binário Duplo | 1,87 | 1,87 |
| 1 | **74HC139** | CI Decodificador (Dual 2-to-4) | 1,75 | 1,75 |
| 1 | **74HC4040** | CI Contador Binário 12 Estágios | 1,65 | 1,65 |
| 1 | **74HC32** | CI Porta Lógica OR (Quad 2-Input) | 1,38 | 1,38 |
| 20 | **Resistor 10kΩ** | Resistores | 0,33 | 6,60 |
| 10 | **Chave Táctil** | Botões | 0,35 | 3,50 |
| 10 | **1N4148** | Diodos | 0,13 | 1,30 |
| 4 | **LED 5mm** | LEDs | 0,00 | 0,00 |

Fonte: Autores, 2025\.

Os componentes marcados com custo zero já constam no estoque da equipe, não sendo necessária nova aquisição.

**Tabela 4 \-** Resumo Orçamentário do Projeto

| Descrição do Custo | Valor (R$) |
| :---: | :---: |
| Subtotal Componentes Eletrônicos | R$ 41,75 |
| Frete Estimado (TiggerCOMP) | R$ 36,00 |
| **CUSTO TOTAL DO PROJETO** | **R$ 77,75** |

Fonte: Autores, 2025\.

A estimativa orçamentária apresentada nas Tabelas 3 e 4 baseia-se em cotação realizada na loja especializada *TiggerCOMP*, considerando os valores de varejo vigentes na data do levantamento. O custo total inclui a previsão de frete para a região, consolidando o investimento necessário para a materialização do projeto.

# **5 TESTES, VALIDAÇÃO E PRINTS DO FUNCIONAMENTO** {#5-testes,-validação-e-prints-do-funcionamento}

Isso aqui eu não consigo fazer.

# **6 CONCLUSÃO** {#6-conclusão}

O desenvolvimento do projeto Jogo da Memória “Genius” Digital proporcionou à equipe uma compreensão prática e aprofundada sobre o funcionamento de sistemas digitais sequenciais e combinacionais. A restrição imposta de não utilizar microcontroladores revelou-se um desafio valioso, exigindo a implementação de blocos lógicos mais sufisticados utilizando somente CIs. O principal aprendizado técnico consolidado foi o domínio sobre a sincronização de sinais, onde o entendimento do clock e dos tempos de propagação dos componentes mostrou-se vital para o funcionamento harmonioso entre contadores, memórias e comparadores.  
Durante a elaboração do projeto, a equipe enfrentou desafios significativos na etapa de simulação. Uma das maiores dificuldades encontradas foi a definição da arquitetura de controle de turnos (alternância automática entre a exibição da sequência pelo "computador" e a resposta do jogador), juntamente com a lógica de validação da jogada do jogador (acerto ou erro). A lógica necessária para arbitrar os estados mostrou-se complexa, exigindo um planejamento rigoroso do multiplexador e dos sinais de enable, ponto que ainda apresenta espaço para otimização na versão atual. Adicionalmente, no levantamento de componentes, houve o obstáculo logístico referente ao comparador 74HC85, cuja disponibilidade no mercado local é predominante em encapsulamento SMD.  
**Falar aqui o que você melhoraria (Murilo provavelmente pode mandar um áudio)**  
Apesar das dificuldades, o projeto atende a todos os requisitos propostos pelo professor a fim de compor a nota da segunda atividade avaliativa (realização deste projeto). Com o diagrama de fiação em mãos, juntamente com os resultados das simulações no Proteus, será possível dar continuidade no projeto com a construção física do mesmo, atividade esta que deverá compor a nota 3 do curso.

# **REFERÊNCIAS** {#referências}

FLOYD, Thomas L. **Sistemas digitais: fundamentos e aplicações. 9**. ed. Porto Alegre: Bookman, 2009\.

TOCCI, Ronald J.; WIDMER, Neal S.; MOSS, Gregory L. **Sistemas digitais: princípios e aplicações**. 11\. ed. São Paulo: Pearson, 2018\.