<p align="center"><img src="../estante_x/web/icono.svg" width="110" alt="Logo do Estante X"></p>

<h1 align="center">Estante X</h1>

<p align="center"><a href="../README.md">Español</a> · <a href="README.en.md">English</a> · <a href="README.zh.md">中文</a> · <a href="README.hi.md">हिन्दी</a> · <a href="README.ar.md">العربية</a> · <a href="README.fr.md">Français</a> · <b>Português (Brasil)</b> · <a href="README.ja.md">日本語</a> · <a href="README.ru.md">Русский</a></p>

> Esta tradução foi feita automaticamente a partir do manual em espanhol e pode ter erros. Se o português é a sua língua materna, correções são muito bem-vindas: abra uma issue ou um pull request no GitHub. O código-fonte e os nomes de arquivos e pastas estão em espanhol.

Um launcher de jogos para Linux e Windows que mostra sua biblioteca em uma estante 3D. Reúne jogos do Steam, Lutris, Heroic (Epic, GOG, Amazon), emuladores e executáveis próprios; acompanha suas partidas, recompensa você com conquistas e desafios semanais, salva capturas e clipes pelo controle, pode ser comandado pelo celular e permite jogar de outro computador com o Moonlight. Cada pessoa da casa tem seu perfil, com seu progresso, suas notas e seu idioma: a interface está em espanhol, inglês, chinês mandarim, hindi, árabe, francês, português do Brasil, japonês e russo.

Foi pensado para Arch Linux com KDE Plasma e funciona em qualquer distribuição com Python 3.10 ou superior e Qt 6; para Debian e Ubuntu há um pacote `.deb`. A versão para Windows está pronta, mas ainda não foi testada em um computador real. O controle remoto tem aplicativo para Android, Linux e Windows.

> **Versão 1.0:** o controle remoto, o streaming com Sunshine e Moonlight e a sincronização entre computadores ficam ocultos nesta versão e voltam em uma atualização futura. Em troca, tudo funciona com o controle: as configurações, o editor de jogos e um ponteiro para o navegador.

![Estante](capturas/estanteria.jpg)

> As capturas usam jogos fictícios com capas geradas para a demonstração. A maioria mostra a interface em espanhol.

## Índice

1. [Capturas](#capturas)
2. [Instalação](#instalação)
3. [Primeiros passos](#primeiros-passos)
4. [Manual de uso](#manual-de-uso)
5. [Controles](#controles)
6. [Onde seus dados ficam salvos](#onde-seus-dados-ficam-salvos)
7. [Como modificar o Estante X](#como-modificar-o-estante-x)
8. [Solução de problemas](#solução-de-problemas)
9. [Licença](#licença)

## Capturas

| | |
|---|---|
| ![Interface em inglês](capturas/idioma-en.jpg) Interface em inglês | ![Interface em árabe](capturas/idioma-ar.jpg) Árabe, da direita para a esquerda |
| ![Interface em japonês](capturas/idioma-ja.jpg) Japonês | ![Teclado cirílico](capturas/idioma-ru.jpg) Russo, com o teclado na tela em cirílico |
| ![Tema neon](capturas/tema-neon.jpg) Tema neon | ![Tema minimalista de dia](capturas/tema-minimalista.jpg) Tema minimalista, ambiente de dia |
| ![Madeira ao entardecer](capturas/tema-madera-atardecer.jpg) Madeira ao entardecer | ![Menu do jogo](capturas/menu-juego.jpg) Menu do jogo, usável com o controle |
| ![Conquistas](capturas/logros.jpg) Conquistas e níveis | ![Estatísticas](capturas/estadisticas.jpg) Estatísticas |
| ![Galeria](capturas/galeria.jpg) Galeria de capturas emolduradas | ![Captura emoldurada](capturas/captura-enmarcada.jpg) Visualizador de captura |
| ![Tela de carregamento](capturas/pantalla-de-carga.jpg) Tela de carregamento | ![Aviso de conquista](capturas/aviso-logro.jpg) Aviso de conquista desbloqueada |
| ![Teclado na tela](capturas/teclado.jpg) Teclado na tela | ![Menu rápido](capturas/menu-rapido.jpg) Menu rápido do controle |
| ![Navegador integrado](capturas/navegador.jpg) Navegador integrado com abas | ![Configurações](capturas/ajustes.png) Configurações |
| ![Desafios da semana](capturas/retos.jpg) Desafios da semana | ![Roleta](capturas/ruleta.jpg) Roleta: qual jogo? |
| ![Clipes na galeria](capturas/galeria-clips.jpg) Clipes e capturas na galeria | ![QR code do controle remoto](capturas/codigo-qr.jpg) QR code do controle remoto |
| ![Escolher perfil](capturas/perfiles.jpg) Escolha do perfil ao iniciar | ![PIN do perfil](capturas/pin.jpg) PIN opcional por perfil |
| ![Vitrine](capturas/vitrina.jpg) Vitrine: a caixa aberta com o disco | ![Nota e duração](capturas/nota-y-duracion.jpg) Nota do jogo e tempo para completar |
| ![Jogos novos](capturas/nuevos.jpg) Jogos novos encontrados, adicionados se você quiser | ![Decoração de época](capturas/temporada.jpg) Decoração de época (Halloween) |
| ![Animação de abertura](capturas/arranque.jpg) Animação de abertura | <img src="capturas/remoto-escritorio.png" width="260" alt="Estante X Remoto"> Estante X Remoto: escolher o PC a partir de outro computador |
| ![Retrospectiva do ano](capturas/resumen-del-anio.jpg) Retrospectiva do ano | ![Lista de desejos](capturas/lista-de-deseos.jpg) Lista de desejos com preços |
| ![Jogos salvos](capturas/partidas-guardadas.jpg) Cópias dos jogos salvos | ![Diagnóstico de desempenho](capturas/diagnostico.jpg) Diagnóstico de desempenho (F3) |
| ![Desempenho por jogo](capturas/rendimiento.png) Desempenho por jogo | <img src="capturas/control-remoto.png" width="260" alt="Controle remoto pelo celular"> Controle remoto pelo celular |

## Instalação

### Requisitos

| Necessário | Para quê |
|---|---|
| Python 3.10 ou superior | Executar o Estante X |
| PyQt6 e PyQt6-WebEngine | Janela, estante e navegador |
| psutil e Pillow (só Windows, incluídos no instalador) | Acompanhar os jogos abertos e tirar capturas |

| Opcional | Para quê |
|---|---|
| python-evdev | Usar o controle com o jogo aberto (capturas) e no navegador |
| spectacle | Tirar capturas no KDE Plasma (grim, gnome-screenshot ou ImageMagick também servem) |
| gpu-screen-recorder e ffmpeg | Clipes dos últimos segundos e suas miniaturas; o ffmpeg também salva os trailers do Steam |
| yt-dlp | Vídeos de fundo do YouTube e de outros sites |
| python-yaml (PyYAML) | Cópias dos jogos salvos (lê a lista de jogos do Ludusavi) |
| noto-fonts e noto-fonts-cjk | Mostrar a interface em chinês, japonês, hindi e árabe |
| Sunshine | Jogar de outro computador com o Moonlight |
| gamemode, mangohud, gamescope | Opções de desempenho por jogo |
| retroarch e seus núcleos | Jogos de emuladores |
| Steam, Lutris, Heroic | Importar suas bibliotecas |

### Com o instalador (recomendado)

```bash
git clone https://github.com/ArukouFX/estante-x.git
cd estante-x
./instalar.sh                  # inicia sozinho ao entrar na sessão
./instalar.sh --sin-autoinicio # sem início automático
```

O instalador detecta seu sistema:

- **Arch e derivadas** (pacman): instala `python-pyqt6` e `python-pyqt6-webengine` e oferece os opcionais.
- **Debian, Ubuntu e derivadas** (apt): instala `python3-pyqt6` e `python3-pyqt6.qtwebengine` e oferece `python3-evdev`, `gamemode` e `mangohud`.
- **Outras distribuições**: cria um ambiente virtual `.venv` dentro do repositório e instala as dependências com pip.

Depois cria o comando `estante-x` em `~/.local/bin`, a entrada no menu de aplicativos e, se você não usar `--sin-autoinicio`, o início automático.

O Estante X roda a partir da pasta do repositório: não mova nem apague essa pasta depois de instalar. Para atualizar, basta `git pull` ou o botão **+ > Procurar atualizações**.

### Como pacote do Arch

O repositório inclui um `PKGBUILD` (`estante-x-git`) que instala o Estante X em `/usr/share/estante-x`:

```bash
git clone https://github.com/ArukouFX/estante-x.git
cd estante-x
makepkg -si
```

Nesse caso, atualize rodando `makepkg -si` de novo ou com seu assistente do AUR.

### Pacote .deb (Debian, Ubuntu, KDE neon)

Baixe `estante-x_<versão>_all.deb` da [página de versões](https://github.com/ArukouFX/estante-x/releases) e instale:

```bash
sudo apt install ./estante-x_0.8.0_all.deb
```

Ele instala as dependências do Qt do sistema e adiciona **Estante X** e **Estante X Remoto** ao menu. Para atualizar, instale o `.deb` da versão nova. Para gerar o pacote você mesmo: `./herramientas/construir-deb.sh` (o resultado fica em `dist/`).

### Flatpak

```bash
flatpak install flathub org.kde.Sdk//6.9 com.riverbankcomputing.PyQt.BaseApp//6.9
flatpak-builder --user --install --force-clean compilado flatpak/io.github.ArukouFX.EstanteX.yml
flatpak run io.github.ArukouFX.EstanteX
```

Cada versão publicada no GitHub também inclui o arquivo `EstanteX-<versão>.flatpak`, que se instala com `flatpak install --user EstanteX-<versão>.flatpak`. Dentro do Flatpak, os jogos, Steam, Lutris, Heroic, ffmpeg e as ferramentas de captura são executados no sistema com `flatpak-spawn --host`, então precisam estar instalados no computador. O tempo de jogo dos títulos que se separam do seu inicializador (alguns do Wine) pode ser medido com menos precisão do que no pacote normal.

### Windows (não testado)

> A versão para Windows está pronta, mas ainda não foi testada em um computador real. Se você testar, conte em uma issue o que funciona e o que não funciona.

Baixe `EstanteX-<versão>-Windows.exe` da [página de versões](https://github.com/ArukouFX/estante-x/releases) e execute. O instalador adiciona **Estante X** e **Estante X Remoto** ao menu Iniciar e, se você marcar a opção, abre o Estante X ao entrar na sessão.

Diferenças em relação ao Linux:

- O controle é lido por XInput (controles de Xbox e compatíveis); as combinações com o botão central funcionam do mesmo jeito.
- O próprio Estante X tira as capturas. Os clipes precisam do ffmpeg (`winget install ffmpeg`), que grava a tela em trechos de 5 segundos.
- Steam, Heroic e RetroArch são procurados nas pastas do Windows. Lutris, GameMode, MangoHud e gamescope não existem no Windows.
- A partir do código: instale o Python 3.12, execute `pip install PyQt6 PyQt6-WebEngine psutil Pillow` e depois `python -m estante_x --ventana`. O instalador é gerado com `pyinstaller herramientas/windows/estante-x.spec` e depois com o Inno Setup usando `herramientas/windows/estante-x.iss`.

### Sem instalar

```bash
git clone https://github.com/ArukouFX/estante-x.git
cd estante-x
./estante-x --ventana
```

### Desinstalar

```bash
rm -f ~/.local/bin/estante-x ~/.local/share/applications/estante-x.desktop ~/.local/share/applications/estante-x-remoto.desktop ~/.config/autostart/estante-x.desktop
rm -rf ~/.config/estante-x ~/.local/share/estante-x   # isto também apaga seu catálogo, progresso e capturas
```

Com o pacote `.deb`: `sudo apt remove estante-x`. No Windows: **Configurações > Aplicativos > Estante X > Desinstalar**.

## Primeiros passos

Na primeira vez, abre o **assistente de boas-vindas**: idioma, tema, tamanho do texto, como usar o controle e importação de jogos. Ele pode ser repetido em **Configurações > Sistema**.

1. Abra o Estante X. Na primeira vez aparece **Quem vai jogar?**: escolha o perfil criado com seu nome de usuário ou crie outros. Daí em diante ele inicia com o último perfil usado.
2. Se a estante estiver vazia, toque em **+** na barra superior.
3. Escolha **Importar > Do Steam**, **Do Lutris** ou **Do Heroic**. Capas, descrições e gêneros são baixados em segundo plano.
4. Para um jogo que não está em nenhuma loja, use **Adicionar jogo…**: escolha o executável (se for um `.exe`, o comando é completado com `wine`), uma capa vertical e, se quiser, um fundo horizontal.
5. Para emuladores, use **Importar > Pasta de ROMs…** e escolha o sistema e a pasta. Cada sistema tem sua própria prateleira.
6. Escolha um jogo com as setas ou o controle e pressione **Enter** ou **A** para jogar.

## Manual de uso

### A estante

Os jogos ficam em pé, como livros. O escolhido sai da prateleira, gira para mostrar a capa e o fundo da tela assume sua arte. As prateleiras aparecem nesta ordem, e um jogo pode estar em várias:

1. **Favoritos**
2. **Jogados recentemente**
3. **Em andamento**
4. **Pendentes**
5. Suas **categorias** (incluindo uma prateleira por sistema de emulador)
6. **Todos**

Abaixo aparece a ficha do jogo: status, origem, gêneros, conquistas obtidas, descrição, sua nota, tempo jogado, última vez que você o abriu e, se você anotou, quanto tempo leva para completar e quantos por cento você já fez.

### Visualizações: estante, grade e lista

A biblioteca pode ser vista de três formas, em **Configurações > Aparência > Visualização da biblioteca** ou **Menu rápido > Visualização**:

- **Estante 3D**: a visualização de sempre, com os jogos de lado.
- **Grade**: uma fileira de capas por estante, como nos consoles. Cima e baixo mudam de estante.
- **Lista**: as estantes como abas e cada jogo em uma linha com origem, tempo jogado, última sessão e estado. Cima e baixo percorrem os jogos; esquerda e direita mudam de estante.

A visualização é de cada perfil.

### Ficha do jogo

Pressione **Y** sobre um jogo (ou **Opções > Ficha do jogo**) para ver tudo junto: capa, estado, gêneros e categorias, descrição, sua nota, tempo total e dos últimos 30 dias, número de sessões, sessão mais longa, primeira e última sessão, conquistas do jogo, capturas e cópias de jogos salvos. Pela ficha você joga (**A**), marca como favorito (**X**), abre as opções (**Y**), o editor, as capturas e as conquistas.

### Busca e filtros

A busca ignora maiúsculas e acentos, aceita as palavras em qualquer ordem e reconhece iniciais: `gtav` encontra *Grand Theft Auto V*. O botão de filtros da barra (ou **Menu rápido > Filtros**) limita a biblioteca por plataforma, estado, categoria, favoritos ou jogos que funcionam bem no Linux. Os filtros ativos aparecem no canto superior esquerdo, com um botão para limpá-los.

### Configurações e editor de jogos

**Configurações** abre dentro do Estante X e funciona com o controle: cima e baixo percorrem as opções, esquerda e direita mudam o valor, **A** ativa ou abre o teclado na tela, **X** escolhe um arquivo ou uma pasta, **LB/RB** mudam de seção e **B** volta. As mudanças são aplicadas na hora. As seções são Aparência, Acessibilidade, Som, Controle, Clipes, Salvos, Contas e Sistema.

**Adicionar jogo…** e **Editar…** usam a mesma tela, com as seções Geral, Imagens e vídeo, Desempenho, Jogos salvos e Remover.

### Temas

Há seis temas incluídos: **Estante de madeira**, **Neon**, **Minimalista**, **Console moderno**, **Fliperama retrô** (com linhas de televisor e sons de 8 bits) e **Claro**. Em **Configurações > Aparência > Criar ou editar temas…** você cria um tema próprio a partir do que está em uso: escolhe a estante, a cor de destaque, a segunda cor, a cor de fundo e a tipografia. O editor abre de lado para ver as mudanças na estante na hora. Os temas próprios são salvos como arquivos `.json` em `~/.config/estante-x/temas/` e podem ser copiados para outro computador.

Com **Cor de destaque tirada da capa do jogo escolhido**, o destaque acompanha a capa de cada jogo.

### Acessibilidade

Em **Configurações > Acessibilidade**: tamanho do texto (pequeno, normal, grande ou muito grande), alto contraste e reduzir animações (sem giro das caixas, poeira nem transições longas).

### Ponteiro do controle

No navegador e nas janelas do Estante X, o controle move um ponteiro:

| Controle | Ação |
|---|---|
| Analógico esquerdo | Mover o ponteiro |
| A | Clique (segurado, arrasta) |
| Analógico direito | Rolar a página |
| LT segurado | Ponteiro lento, para mirar com precisão |
| B | Voltar ou fechar a janela |

O ponteiro se aproxima sozinho de links e botões próximos. A velocidade, a zona morta dos analógicos, a direção da rolagem, a aproximação e a vibração são ajustadas em **Configurações > Controle**. O direcional continua percorrendo os links como antes.

### Notificações

Os avisos e conquistas ficam guardados em **Menu rápido > Notificações**, caso você não tenha visto.

### Perfis

Cada perfil tem seus favoritos, status, tempo jogado, conquistas, níveis, desafios, notas, aparência (tema, ambiente, som, escala) e idioma. O catálogo de jogos e as capturas são compartilhados.

- **Na primeira vez** que você abre esta versão aparece **Quem vai jogar?** com avatares grandes. Seus dados anteriores passam para o primeiro perfil, com seu nome de usuário.
- **Depois** ele inicia direto com o último perfil usado. Se esse perfil tiver PIN, ele é pedido ao iniciar.
- **Trocar de perfil**: o avatar da barra superior ou **Menu rápido > Trocar de perfil**.
- **Criar, editar ou apagar**: em **Quem vai jogar?**, o cartão **Novo perfil**; com **Y** (ou clique direito) sobre um perfil você edita nome, cor e PIN, ou o apaga.
- **PIN**: opcional, de 4 a 6 números, digitado com o controle no teclado numérico ou com o teclado físico. É salvo com hash (PBKDF2), nunca em texto puro.

### Vitrine

Pressione **V**, **R3** ou **Opções > Ver na vitrine**. O jogo sai da estante em tamanho grande, a caixa se abre e o disco, com a capa impressa, gira ao lado do encarte com seu tempo, conquistas, duração estimada e nota. **←/→** troca de jogo sem sair, **X** abre ou fecha a caixa, **A** joga e **B** volta.

### Notas, duração e vídeos de fundo

Nas **Opções** do jogo:

- **Adicionar nota**: um lembrete curto, como onde você parou. É digitada com o teclado na tela ou o físico. É pessoal de cada perfil.
- **Tempo para completar**: digite as horas (por exemplo `25` ou `25-60`), consulte no **IGDB** se você informou credenciais em Configurações > Contas, ou abra a busca do **HowLongToBeat** no navegador integrado.
- **Vídeo de fundo**: depois de alguns segundos em um jogo, o vídeo dele toca sem som atrás da estante. Pode ser o **trailer do Steam** (uma cópia local de 90 segundos é salva com o ffmpeg), um **link** (arquivo direto, ou YouTube e outros sites com o yt-dlp) ou um **arquivo** do seu computador. Desativa-se em Configurações > Aparência. Os vídeos baixados vão para `~/.local/share/estante-x/videos/`.

### Jogos novos

Ao iniciar e a cada meia hora, o Estante X verifica Steam, Lutris, Heroic e as pastas de ROMs que você importou antes. Se encontrar jogos instalados que não estão na estante, o botão **+** mostra quantos e aparece **Jogos novos encontrados**: cada um pode ser **adicionado** ou **ignorado** (não aparece de novo), ou você adiciona todos. Nada é adicionado sem sua confirmação. Desativa-se em Configurações > Sistema.

### A barra superior

Ela flutua sobre a estante e se esconde sozinha depois de alguns segundos. Reaparece ao levar o mouse à borda superior ou ao usar o controle. Da esquerda para a direita:

- **Biblioteca / Navegador**: alterna entre a estante e o navegador integrado.
- **Buscar jogo**: filtra a estante enquanto você digita.
- **+**: adicionar jogo, importar, backup e procurar atualizações.
- **Nível**: seu nível e a experiência para o próximo. Abre as conquistas.
- **Estatísticas**, **teclado na tela**, status do **controle**, **controle remoto** (se ativo) e **rede**.
- **Relógio**, **perfil**, **Configurações** e **Energia** (suspender, reiniciar, desligar, sair para a área de trabalho). Reiniciar e desligar pedem um segundo toque para confirmar.

No modo navegador, a mesma barra mostra voltar, avançar, recarregar, o endereço e as abas.

### Ao jogar

1. A caixa voa em direção à tela e aparece uma tela de carregamento com a arte do jogo.
2. O Estante X acompanha o processo do jogo:
   - Steam: pelo número do jogo.
   - Lutris: por `lutris-wrapper`.
   - Heroic: pela pasta de instalação.
   - Os demais: pelo grupo de processos que eles criam, incluindo o Wine.
3. Quando a janela do jogo ganha o foco, o Estante X se esconde. Se nada ganhar o foco, ele se esconde mesmo assim após 45 segundos.
4. Ao fechar o jogo, o Estante X volta sozinho, registra a sessão, soma o tempo e verifica as conquistas.

Se o jogo não aparecer em 3 minutos, o carregamento é cancelado e o Estante X continua visível. Você pode cancelar a espera com **Esc** ou **B**. Enquanto ele estiver escondido, o ícone da bandeja do sistema permite mostrá-lo de novo.

### Status, conquistas e níveis

Cada jogo pode estar **pendente**, **em andamento**, **concluído** ou **abandonado** (menu do jogo > Status). Um jogo sem status ou pendente passa sozinho para «em andamento» na primeira vez que você joga.

**Conquistas por jogo (9 em cada um)**

| Conquista | Como conseguir | XP |
|---|---|---|
| Primeiro passo | Jogar pela primeira vez pelo Estante X | 10 |
| Aquecendo os motores | 1 hora de jogo | 15 |
| Dedicação | 10 horas | 40 |
| Veterano | 50 horas | 100 |
| O retorno | Voltar depois de 14 dias ou mais sem jogar | 25 |
| Constância | Jogar 3 dias seguidos | 30 |
| Missão cumprida | Marcar como concluído | 100 |
| Resgate do esquecimento | Concluir um jogo que estava pendente ou abandonado | 50 |
| Fotógrafo | 5 capturas do jogo | 15 |

**Conquistas gerais (14)**

| Conquista | Como conseguir | XP |
|---|---|---|
| Colecionador, Grande coleção, Biblioteca viva | 10, 25 e 50 jogos na estante | 20, 40, 80 |
| Explorador, Viajante | Jogar 5 e 15 jogos diferentes | 30, 80 |
| Semana perfeita, Imparável | Jogar 7 e 30 dias seguidos | 70, 250 |
| Caçador de finais, Completista | Concluir 3 e 10 jogos | 80, 200 |
| Maratona | Uma sessão de 3 horas seguidas | 40 |
| Coruja | Terminar uma sessão entre 2 e 5 da madrugada | 15 |
| Madrugador | Começar a jogar entre 6 e 8 da manhã | 15 |
| Museu pessoal | 25 capturas no total | 40 |
| Cem horas | 100 horas somando todos os jogos | 120 |

A experiência sobe seu nível: o nível 2 pede 100 XP, o 3 pede 250 e cada nível seguinte pede um pouco mais.

### Conquistas do Steam e do RetroAchievements

Em **Configurações > Contas**:

- **Steam**: sua chave da API web (criada em steamcommunity.com/dev/apikey) e seu SteamID; se deixar vazio, ele é obtido do último usuário que entrou no Steam no PC. Seu perfil do Steam precisa mostrar os detalhes de jogo como públicos.
- **RetroAchievements**: seu usuário e a chave da API web (no retroachievements.org, nas configurações da sua conta). Os jogos são encontrados pelo nome das ROMs importadas.

Com isso, **Conquistas do jogo** também mostra as conquistas reais da loja, com ícone e data. As respostas ficam guardadas por seis horas para não consultar as APIs a cada visita.

### Desafios da semana

Toda segunda aparecem três desafios novos com experiência extra, escolhidos conforme sua biblioteca: jogar seus pendentes, voltar a um jogo esquecido, uma sessão longa em um jogo em andamento, concluir um jogo, jogar vários jogos ou vários dias, ou salvar capturas e clipes. O botão com a bandeira na barra mostra quantos você já cumpriu.

### Roleta

Não sabe o que jogar? O botão do dado (ou a tecla **R**) gira a prateleira de pendentes, ou a de todos se você não tiver pendentes, e para em um jogo aleatório. Você pode jogar ou girar de novo.

### Estatísticas

Tempo total, últimos 7 dias, sequência atual e melhor sequência, jogos concluídos, gráfico dos últimos 14 dias, os cinco jogos mais jogados e a divisão por status. Só contam as sessões iniciadas pelo Estante X.

### Capturas

Com o `python-evdev` instalado, o Estante X lê o controle mesmo com o jogo aberto. Escolha a combinação em **Configurações > Controle**:

- Botão Compartilhar (controles Xbox Series)
- Exibir + RB
- Exibir + LB
- Guia + A

A captura é tirada com o Spectacle (ou a ferramenta disponível), toca um som de obturador e ela é salva na galeria do jogo aberto. A galeria (botão **Capturas** da ficha ou tecla **C**) mostra suas capturas e as do Steam emolduradas conforme o tema. No visualizador você pode:

- **Usar como fundo** (X): coloca essa captura como fundo do jogo.
- **Abrir pasta**: abre a pasta das capturas.
- **Excluir** (Y): pede um segundo toque para confirmar.

### Clipes

Com o `gpu-screen-recorder` instalado, enquanto você joga os últimos 30 segundos ficam na memória (a duração muda em Configurações > Clipes). Ao pressionar a combinação de clipe (Exibir + LB por padrão), esse trecho é salvo como vídeo na galeria do jogo. A gravação usa a placa de vídeo e quase não afeta o desempenho.

Para não encher o disco:

- Os clipes são apagados sozinhos após 30 dias.
- Se os clipes passarem de 10 GB no total, os mais antigos são apagados primeiro.
- Os dois valores mudam em Configurações > Clipes. Clipes marcados com **Manter sempre** nunca são apagados.
- **Enviar ao YouTube** abre a página de envio do YouTube no navegador integrado com sua conta; ao tocar em “Selecionar arquivos”, o clipe é anexado sozinho. Depois, **Já enviei: apagar cópia** libera o espaço.

O envio é feito pelo navegador e não pela API do YouTube porque o Google bloqueia como privados, sem possibilidade de recurso, os vídeos enviados com projetos de API não auditados.

### Jogar de outro computador (streaming)

> Não disponível na versão 1.0: volta em uma atualização futura.

O Estante X se integra ao **Sunshine**, que transmite o PC, e ao **Moonlight**, que o recebe em um notebook, celular ou TV:

1. No PC: `./herramientas/instalar-streaming.sh`. Instala o Sunshine pelo AUR, dá a ele permissão de captura, o deixa como serviço, ativa a descoberta na rede e o ligar a distância (Wake-on-LAN), e oferece o gpu-screen-recorder para os clipes.
2. Abra `https://localhost:47990` e crie o usuário do Sunshine. O script também abre as portas no firewall (ufw ou firewalld) e mostra o IP do PC.
3. No Estante X: Configurações > Streaming > **Enviar biblioteca ao Sunshine agora**. Se deixar a opção automática ativada, a lista se atualiza sozinha quando seu catálogo muda.
4. No notebook com Debian, Ubuntu ou KDE neon: `./herramientas/instalar-moonlight-debian.sh AA:BB:CC:DD:EE:FF`, com o MAC mostrado em Configurações > Streaming. Instala o Moonlight e um atalho para ligar o PC.
5. Abra o Moonlight, escolha o PC e digite no Sunshine o PIN que ele mostrar.

No Moonlight aparecem o **Estante X** e cada jogo com sua capa. Ao escolher um jogo, o Estante X o abre no PC (com contagem de tempo, conquistas e clipes) e o Sunshine o transmite. Sem monitor conectado, a captura precisa de uma saída de vídeo ativa: use um adaptador HDMI “dummy” ou uma tela virtual.

### Desempenho por jogo

Menu do jogo > **Desempenho…**:

- GameMode
- MangoHud
- Gamescope, com suas opções (por exemplo `-W 2560 -H 1440 -r 144`)
- Variáveis de ambiente, uma por linha
- Argumentos extras

Onde são aplicados depende da origem do jogo:

- **Jogos próprios e emuladores**: aplicados ao iniciá-los.
- **Steam**: os argumentos são enviados pelo Estante X, mas o resto é aplicado pelo Steam. A caixa de diálogo gera a linha para colar em Propriedades > Opções de inicialização.
- **Lutris e Heroic**: têm configurações próprias; ative-as lá.

### Navegador integrado

Abas, histórico e sessões salvas (você continua conectado aos seus sites). Os downloads vão para `~/Downloads`. Com o controle:

- Cima e baixo rolam a página.
- Esquerda e direita percorrem os links.
- A abre o link escolhido e B volta.
- LB e RB trocam de aba.
- Y abre o teclado na tela.

### Teclado na tela

Serve para buscar jogos, digitar endereços e preencher campos de páginas web. Ele abre:

- Pelo botão de teclado da barra ou com **L3**.
- Sozinho, quando você entra com o controle em um campo de texto de uma página.

Controles:

- A digita a tecla marcada, B apaga, X insere um espaço e Y ativa as maiúsculas.
- A tecla ´ acentua a vogal seguinte.
- Menu confirma e Exibir fecha.
- Em russo e em árabe, uma tecla alterna entre esse alfabeto e o latino.

Você também pode digitar com o teclado físico.

### Controle remoto

> Não disponível na versão 1.0: volta em uma atualização futura.

1. Ative em **Configurações > Controle remoto**. É gerado um PIN de 6 dígitos.
2. No celular ou notebook, conectados à mesma rede, abra o endereço mostrado ali (por exemplo `http://<IP do seu PC>:8765`).
3. Digite o PIN.

Você também pode escanear o **QR code** mostrado em Menu rápido > Controle remoto.

Por ali você pode:

- Buscar e filtrar sua biblioteca e abrir jogos.
- Tirar capturas e clipes do jogo em andamento, ou fechá-lo.
- Mostrar o Estante X, e suspender ou desligar o PC.

Ações delicadas pedem um segundo toque. Com “Adicionar à tela inicial” no navegador do celular, ele fica como um app. Após 5 tentativas erradas, o PIN é bloqueado por um minuto. **Trocar PIN** desconecta os dispositivos que já tinham entrado. Pensado só para a rede de casa: não o exponha à internet.

#### Aplicativos do controle remoto

Além do navegador, há aplicativos que encontram sozinhos os PCs da casa com o controle remoto ativado:

- **Android**: instale `EstanteX-Remoto.apk` da [página de versões](https://github.com/ArukouFX/estante-x/releases) (Android 7 ou superior; é preciso permitir a instalação de apps de fontes desconhecidas).
- **Linux e Windows**: o **Estante X Remoto** vem com o Estante X, no menu de aplicativos ou com `estante-x --remoto`. Serve, por exemplo, para controlar o PC da sala a partir do notebook.

Se encontrar um único PC, conecta direto; se houver vários, escolha na lista ou digite o endereço. Da próxima vez, volta ao último usado. O PIN é pedido uma única vez por aparelho. **Esc** (ou Voltar no Android) retorna à lista. A busca usa a porta **8764/UDP**: se o PC não aparecer, libere-a no firewall do PC.

#### Galeria e avisos no celular

A página do controle remoto e os aplicativos têm uma aba **Galeria** com as últimas capturas e clipes de todos os jogos: dá para ver no celular e baixar. Além disso, o celular recebe os avisos do PC (conquistas, quedas de preço, tempo de jogo, downloads concluídos). Os aplicativos de Android e de desktop mostram esses avisos como notificações do sistema enquanto estão abertos.

### Estantes automáticas

Além de Favoritos, Em andamento, Pendentes e suas categorias, o Estante X monta estantes que se preenchem sozinhas:

- **Quase terminados**: você já jogou pelo menos 70% do tempo estimado para terminar.
- **Para uma tarde**: terminam em menos de 5 horas.
- **Nunca jogados**: você nunca os abriu pelo Estante X.
- **Faz tempo que você não joga**: em andamento, mas sem jogar há mais de 60 dias.
- **Funcionam bem no Linux**: nativos ou com nota Ouro ou Platina no ProtonDB.

Uma estante aparece quando tem pelo menos dois jogos. Escolha quais em **Configurações > Aparência > Estantes automáticas**.

### Compatibilidade com Linux (ProtonDB)

No Linux, a ficha de cada jogo da Steam mostra se ele tem versão nativa ou a nota no ProtonDB (Platina, Ouro, Prata, Bronze ou Não funciona), segundo os relatos da comunidade. A verificação é diária e você recebe um aviso se a nota mudar. Desative em **Configurações > Sistema**.

### Retrospectiva do ano

**Menu rápido > Retrospectiva do ano** mostra suas horas, dias com partidas, jogos diferentes e novos, os mais jogados, o tempo mês a mês e por dia da semana, seu horário favorito, a sessão mais longa, a melhor sequência, conquistas, jogos terminados e capturas, comparando com o ano anterior. As setas ou os botões do topo mudam o ano. A partir de meados de dezembro, um aviso informa quando a retrospectiva está pronta.

### Jogos salvos

Antes e depois de cada partida, o Estante X copia os jogos salvos para um arquivo `.zip`, só se algo mudou, e guarda as últimas 10 cópias (mude em **Configurações > Salvos**). No menu do jogo, **Jogos salvos** mostra as cópias, permite fazer uma na hora e restaurar qualquer uma; ao restaurar, o estado atual é copiado antes.

O local onde cada jogo salva vem da lista pública do [Ludusavi](https://github.com/mtkennerly/ludusavi-manifest), baixada uma vez por semana; é preciso o PyYAML (`python-yaml`). Funciona com jogos nativos e com jogos de Windows dentro do Proton, Wine ou Heroic. Se um jogo não aparecer, indique a pasta em **Editar > Jogos salvos**.

### Limites de tempo

Cada perfil pode ter um limite de minutos por dia (diferente nos dias úteis e no fim de semana) e um horário permitido. Configure ao editar o perfil, em **Limites de tempo…**; é pedido um **PIN de controle**, criado na primeira vez e diferente do PIN dos perfis.

O Estante X avisa 10 minutos e 1 minuto antes. Quando o tempo acaba, conforme a escolha, só avisa ou fecha o jogo um minuto depois. Com o tempo esgotado não dá para abrir jogos pelo Estante X, a não ser que alguém digite o PIN de controle para dar mais 30 minutos. É um limite para a casa, não um bloqueio de segurança: conta os jogos abertos pelo Estante X (e pelos computadores sincronizados).

### Lista de desejos

**Menu rápido > Lista de desejos** guarda os jogos que você quer comprar. **Adicionar jogo…** busca pelo nome na Steam (e no CheapShark se não estiver na Steam). O Estante X confere os preços a cada 6 horas e avisa quando algum baixa, também no celular. Os preços da Steam ficam na moeda da sua região; os do CheapShark, em dólares. **Ver na loja** abre a página no navegador integrado.

### Status no Discord

Com o Discord aberto no PC, seu status pode mostrar o jogo aberto pelo Estante X e há quanto tempo você está jogando. Crie uma vez um aplicativo em [discord.com/developers/applications](https://discord.com/developers/applications) (o nome dele aparece em “Jogando…”, por exemplo Estante X) e cole o “Application ID” em **Configurações > Contas**.

### Sincronização entre computadores

> Não disponível na versão 1.0: volta em uma atualização futura.

Por exemplo, com o PC e o notebook: ative em **Configurações > Sincronização** em cada computador com o mesmo código (o botão **Gerar** cria um). São compartilhados os perfis (com o PIN), os ajustes de aparência, favoritos, estados, notas, tempo jogado, conquistas e nível; cada computador mantém o próprio catálogo, e os jogos são reconhecidos pelo ID da Steam ou pelo nome. Sincroniza ao iniciar, ao fechar um jogo e a cada 5 minutos, ou com **+ > Sincronizar agora**.

Se os dois computadores tiverem um perfil com o mesmo nome, eles viram um só. Em favoritos, estados, notas e ajustes vale a mudança mais recente; sessões e conquistas se somam sem repetir. Usa a porta do controle remoto (8765/TCP por padrão) e a 8764/UDP; cada troca é assinada com o código.

### Modo console

Para ligar o computador direto no Estante X, sem área de trabalho:

```bash
./herramientas/sesion-consola.sh            # adiciona a sessão “Estante X (modo consola)”
./herramientas/sesion-consola.sh --quitar   # remove a sessão
```

Na tela de login, escolha **Estante X (modo consola)**. Usa o gamescope se estiver instalado e, se não, o KWin. O Estante X ocupa a tela toda, e a Steam e os jogos abrem na mesma sessão. **Energia > Sair da sessão** volta à tela de login. Para iniciar sozinho, ative o login automático com essa sessão nas configurações da tela de login (SDDM no KDE).

### Desempenho e modo leve

Se a estante não se move com fluidez:

1. Pressione **F3** (ou **+ > Medir o desempenho**): aparecem os quadros por segundo, o pior quadro, quantas caixas são desenhadas e se o Chromium usa a placa de vídeo. Navegue um pouco pela estante e pressione F3 de novo: um relatório é salvo em `~/.local/share/estante-x/diagnostico.txt`.
2. Se aparecer “Placa de vídeo: não”, o Chromium está desenhando com o processador. O Estante X então ativa o **modo leve** (sem desfoques, brilhos, sombras nem vídeos de fundo). Confira também se **Configurações > Sistema > Usar a placa de vídeo mesmo que o Chromium a tenha na lista de bloqueio** está marcado.
3. O modo leve também pode ser forçado em **Configurações > Sistema > Modo leve > Sempre**.

O Estante X desenha só as caixas perto da câmera, então o tamanho da biblioteca quase não pesa.

### Idiomas

O Estante X usa o idioma do sistema se ele estiver entre os disponíveis: Español, English, 中文（普通话）, हिन्दी, العربية, Français, Português (Brasil), 日本語 e Русский. Ele é trocado em **Configurações > Aparência > Idioma** e é de cada perfil, então cada pessoa da casa pode ter o seu. Ao trocar, a interface recarrega na hora.

- Em árabe a interface é lida da direita para a esquerda.
- O teclado na tela tem o alfabeto cirílico em russo e o árabe em árabe, além do latino. Para chinês, japonês e hindi, use o teclado físico com seu método de entrada.
- Datas, horas e números seguem as convenções de cada idioma, e as descrições do Steam são baixadas nesse idioma quando o Steam o oferece.
- O controle remoto do celular usa o mesmo idioma do perfil ativo.
- Chinês, japonês, hindi e árabe precisam das suas fontes para aparecer bem; o instalador oferece `noto-fonts` e `noto-fonts-cjk`.

> As traduções são automáticas e podem ter erros. Se você fala algum destes idiomas, suas correções são bem-vindas: [como traduzir](#como-traduzir).

### Aparência e som

- **Temas**: estante de madeira, neon e minimalista.
- **Ambiente**: conforme a hora (dia das 7 às 17, entardecer das 17 às 20 e noite no resto) ou fixo.
- **Escala da interface**: de 70 % a 160 %, útil em uma TV.
- **Animação de abertura**: o logo aparece entre dois feixes de luz com as cores do tema; qualquer botão pula.
- **Decoração de época**: Natal (guirlandas nas prateleiras e neve), Ano-Novo (fogos de artifício), Carnaval (confete e bandeirinhas), Halloween (folhas secas e teias de aranha) e primavera do hemisfério sul (pétalas). Ativa-se sozinha conforme a data.
- **Som**: efeitos ao navegar e ao jogar. A música ambiente é gerada sozinha ou toca uma pasta sua (mp3, ogg, opus, flac, wav, m4a); a tecla **M** liga ou silencia.

### Backups

**+ > Backup > Criar backup** salva um `.zip` na sua pasta pessoal com catálogo, perfis, configurações, progresso e capturas. Backups anteriores aos perfis são convertidos ao restaurar. **Restaurar backup…** recupera; antes, salva o estado atual em `~/.config/estante-x/antes-de-restaurar`.

### Se você vinha do mi-launcher

A primeira inicialização copia o catálogo, as configurações, a arte baixada e a sessão do navegador de `~/.config/mi-launcher` e `~/.local/share/mi-launcher`. As pastas antigas ficam intactas; apague-as quando confirmar que está tudo certo.

## Controles

| Teclado | Controle (Xbox) | Ação |
|---|---|---|
| ← → | Direcional ou analógico | Percorrer a prateleira |
| ↑ ↓, Page Up / Page Down | LB / RB | Trocar de prateleira |
| Enter | A | Jogar |
| Esc | B | Voltar, cancelar o carregamento |
| F | X | Favorito |
| Menu, O, clique direito | | Opções do jogo |
| | Y | Ficha do jogo |
| C | | Capturas e clipes do jogo |
| V | R3 | Vitrine |
| R | | Roleta |
| Tab | Exibir | Biblioteca ou navegador |
| | Menu ou Guia | Menu rápido |
| | L3 | Teclado na tela |
| M | | Música sim/não |
| F1 / F2 | | Biblioteca / navegador |
| Ctrl F / Ctrl L | | Buscar jogo / barra de endereço |
| Ctrl T / Ctrl W / F5 | | Nova aba / fechar aba / recarregar |
| F11 / Ctrl Q | | Tela cheia / fechar |

## Onde seus dados ficam salvos

| O quê | Onde |
|---|---|
| Catálogo compartilhado | `~/.config/estante-x/juegos.json` |
| Configurações gerais | `~/.config/estante-x/config.json` |
| Lista de perfis | `~/.config/estante-x/perfiles.json` |
| Temas próprios | `~/.config/estante-x/temas/` |
| Dados de cada perfil (favoritos, tempo, notas, sessões, conquistas, aparência, idioma) | `~/.config/estante-x/perfiles/<id>/` |
| Vídeos de fundo | `~/.local/share/estante-x/videos/` |
| Traduções da interface | `estante_x/idiomas/textos.tsv` (no código) |
| Respostas guardadas do Steam, RetroAchievements e IGDB | `~/.local/share/estante-x/cache/` |
| Capturas | `~/.local/share/estante-x/capturas/<id do jogo>/` |
| Arte baixada | `~/.local/share/estante-x/arte/` |
| Sessão do navegador | `~/.local/share/estante-x/web/` |
| Cópias dos jogos salvos | `~/.local/share/estante-x/guardados/<id do jogo>/` |
| Lista de desejos de cada perfil | `~/.config/estante-x/perfiles/<id>/deseos.json` |
| Relatório de desempenho (F3) | `~/.local/share/estante-x/diagnostico.txt` |

Todos são arquivos JSON legíveis; você pode editá-los com o Estante X fechado.

No Windows, `~/.config/estante-x` é `%APPDATA%\estante-x` e `~/.local/share/estante-x` é `%LOCALAPPDATA%\estante-x`.

## Como modificar o Estante X

### Como ele é feito

O Estante X é um **aplicativo Python com PyQt6**. A interface (estante, barra, menus, telas e teclado) é uma página web local desenhada pelo Qt WebEngine. O Python cuida do sistema: abrir jogos, acompanhar processos, ler o controle, tirar capturas, baixar arte e salvar dados. As duas partes se comunicam pelo **QWebChannel**.

```
estante_x/
  app.py            ponto de entrada (python -m estante_x)
  ventana.py        janela principal; classe Puente com tudo o que a página pode pedir ao Python
  rutas.py          caminhos, versão, configurações padrão e migração do mi-launcher
  perfiles.py       perfis, PIN e dados pessoais de cada um
  idiomas.py        idioma escolhido, tr() e catálogo para a interface web
  idiomas/textos.tsv  tabela de traduções
  externos.py       conquistas do Steam e do RetroAchievements, IGDB e vídeos de fundo
  nuevos.py         detecção de jogos novos
  importadores.py   Steam, Lutris, Heroic e pastas de ROMs (tabela SISTEMAS)
  arte.py           fila de downloads: dados do Steam, capas do Heroic e libretro
  partidas.py       comando final com desempenho, e classe Partida que acompanha o processo
  progreso.py       sessões, conquistas (LOGROS_JUEGO e LOGROS_GENERALES), níveis e estatísticas
  mando.py          leitura do controle por evdev (Linux) ou XInput (Windows) e capturas de tela
  clips.py          clipes com gpu-screen-recorder (Linux) ou ffmpeg em trechos (Windows), limpeza e limite de espaço
  streaming.py      integração com o Sunshine e dados de Wake-on-LAN
  qr.py             gerador próprio de QR codes
  remoto.py         servidor HTTP do controle remoto
  cliente.py        aplicativo Estante X Remoto (estante-x --remoto)
  plataforma.py     diferenças entre sistemas: pastas, processos, abertura de arquivos e comandos de instalação
  complementos.py   recursos da 0.9 ligados à janela (avisos, limites, desejos, sincronização...)
  guardados.py      cópias dos jogos salvos com a lista do Ludusavi
  sincro.py         sincronização entre computadores (exportar, mesclar e assinar)
  limites.py        limites de tempo por perfil e PIN de controle
  resumen.py        retrospectiva do ano
  deseos.py         lista de desejos: busca e preços (Steam e CheapShark)
  compat.py         compatibilidade com Linux (Steam e ProtonDB)
  discord.py        status no Discord pelo canal local
  navegador.py      navegador integrado sem barra própria
  dialogos.py       caixas de diálogo do Qt: jogo, configurações e ROMs
  web/
    estanteria.html estrutura da página
    estanteria.css  estilos, temas e ambiente
    estanteria.js   cena 3D, ficha, som e música
    interfaz.js     barra, menus, telas, teclado, avisos e entrada unificada
    extras.js       perfis, vitrine, vídeos de fundo, jogos novos, abertura e épocas
    idioma.js       T(), formatos de data e número, e tradução dos textos fixos
    iconos.js       ícones SVG
    complementos.js telas da retrospectiva, dos jogos salvos e da lista de desejos
    diagnostico.js  medição de desempenho (F3) e modo leve
    remoto.html     página do celular
herramientas/       streaming, pacote .deb, APK, instalador do Windows (windows/) e textos.py para as traduções
android/            aplicativo do controle remoto para Android (Java, sem dependências)
tests/              testes automáticos
.github/workflows/  testes a cada mudança e publicação de versões
```

### Rodar em modo de desenvolvimento

```bash
ESTANTEX_DEBUG=1 ./estante-x --ventana
```

- `--ventana` abre em uma janela em vez de tela cheia.
- `ESTANTEX_DEBUG=1` mostra no terminal todas as mensagens do console da interface (os erros aparecem sempre).
- Para não mexer na sua biblioteca real, use uma pasta pessoal de teste: `HOME=/tmp/prueba ./estante-x --ventana`.
- As mudanças em `web/` aparecem ao reiniciar o Estante X.
- Testes: `QT_QPA_PLATFORM=offscreen python -m unittest discover -s tests -v`. O GitHub os executa a cada mudança.
- Versões: ao enviar uma tag (`git tag v0.8.0 && git push --tags`), o GitHub gera os pacotes do Arch e do Debian, o instalador do Windows e o APK do Android, e publica a versão com as notas do CHANGELOG.
- APK do Android sem o GitHub: `./herramientas/construir-apk.sh` (precisa do Java 17 e do SDK do Android em `ANDROID_HOME`; o script pede que você aceite as licenças do SDK).

### Comunicação entre o Python e a interface

- **Da página para o Python**: `py("nome", args...)` chama o método de mesmo nome da classe `Puente` em `ventana.py`. Por exemplo, `py("jugar", id)` chama `Puente.jugar`.
- **Do Python para a página**: `self.shelf.js("EX.funcion(...)")` chama funções do objeto `EX` definido no fim de `interfaz.js` (`EX.juegos`, `EX.ajustes`, `EX.vista`, `EX.aviso`, `EX.logros` etc.).
- **Entrada**: teclado, mouse e controle terminam em `entrada(boton)` de `interfaz.js`. Os menus e telas abertos são «camadas» e recebem os botões antes da estante.

### Receitas

**Adicionar uma conquista.** Em `progreso.py`, adicione uma entrada a `LOGROS_GENERALES` com `(título, descrição, xp, ícone, (métrica, meta))`, marcando os textos com `N_("...")`. Se a métrica for nova, calcule-a em `Progreso.metricas`. Para uma conquista por jogo, adicione-a a `LOGROS_JUEGO` e sua condição em `Progreso.evaluar`. Os ícones disponíveis estão em `ICONOS_LOGRO` de `interfaz.js`. Depois rode `python herramientas/textos.py` e traduza os textos novos.

**Adicionar um tema.**
1. Copie em `estanteria.css` as regras de `body[data-tema="minimal"]`, mude o nome e ajuste as cores (`--acento`, `--acento2`, fundo, prateleiras, plaquinhas e molduras da galeria).
2. Adicione-o a `SettingsDialog.TEMAS` em `dialogos.py`.
3. Se quiser música própria do tema, ajuste `musica.generar()` em `estanteria.js`.

**Adicionar um sistema de emulador.** Adicione uma entrada a `SISTEMAS` em `importadores.py`: extensões, núcleos do RetroArch em ordem de preferência, comando de um emulador próprio (com `{rom}`) e o nome do sistema no repositório de miniaturas do libretro.

**Adicionar um importador.**
1. Escreva em `importadores.py` uma função que devolva uma lista de dicionários com pelo menos `nombre`, `comando` e `origen`. Opcionalmente adicione `portada`, `fondo`, `portada_url`, `fondo_url` e `seguir` (pasta que identifica o processo do jogo).
2. Registre-a em `Ventana.do_import` (`ventana.py`) e em `menuImportar()` de `interfaz.js`.
3. Se o jogo abre por outro launcher, adicione o caso dele em `tipo_juego` e `Partida.vivo` (`partidas.py`) para que o Estante X saiba quando ele termina.

**Adicionar uma ação ao menu do jogo.** Adicione um item `{ t, i, accion }` em `UI.menuJuego` (`interfaz.js`), com o texto em `T("...")`. Se precisar do Python, crie um método com `@pyqtSlot` em `Puente`.

### Como traduzir

Todos os textos ficam em uma única tabela, `estante_x/idiomas/textos.tsv`: uma linha por texto, a primeira coluna em espanhol e uma coluna por idioma. Dá para editar com qualquer planilha (separada por tabulações) ou um editor de texto.

1. Corrija ou complete a coluna do seu idioma. Respeite as partes entre chaves, como `{nombre}` ou `{n}`: elas são substituídas por dados.
2. Se você mudar textos no código, rode `python herramientas/textos.py`: ele adiciona à tabela os textos novos e tira os que não são mais usados.
3. Rode os testes: eles verificam que não falta nenhuma tradução e que as chaves coincidem.

No código, os textos são marcados com `tr("...")` em Python e `T("...")` na interface web; os textos fixos do HTML têm o atributo `data-t`. Para adicionar um idioma novo, inclua-o em `CODIGOS`, `NOMBRES` e `LOCALES` em `estante_x/idiomas.py` e adicione sua coluna à tabela.

### Estilo e contribuições

- Código e comentários em espanhol neutro; os textos da interface passam pela tabela de traduções.
- Python com nomes descritivos e sem novas dependências obrigatórias; se algo for opcional, que falhe com um aviso claro (como o `python-evdev`).
- Antes de propor mudanças, rode `python -m pyflakes estante_x tests` e os testes, e teste com `--ventana`.
- As mudanças são propostas com um pull request que explique o que muda e por quê, com uma captura se mexer na interface.

## Roteiro

- Resolver a imagem preta no streaming com Sunshine e Moonlight.
- Testar e aprimorar a versão para Windows em computadores reais.

## Solução de problemas

| Problema | O que fazer |
|---|---|
| Não abre e menciona `QtWebEngineWidgets` | Instale o PyQt6-WebEngine (`python-pyqt6-webengine` no Arch, `python3-pyqt6.qtwebengine` no Debian). |
| A combinação de captura não faz nada | Instale o `python-evdev`. Verifique se seu usuário pode ler `/dev/input/event*`: os controles costumam ser permitidos para a sessão ativa. |
| “Não foi possível tirar a captura” | Instale o `spectacle` (KDE) ou o `grim` (wlroots). |
| O Estante X não volta sozinho ao fechar um jogo | Acontece quando ele não reconhece o processo do jogo. Abra-o pela bandeja do sistema e abra uma issue dizendo a origem do jogo. |
| Um jogo do Steam não aplica GameMode ou MangoHud | Copie a linha gerada pela caixa de Desempenho nas opções de inicialização do Steam. |
| O Moonlight não encontra o PC | Use o IP real do PC (`ip -4 addr`) com o botão + do Moonlight e confira se o firewall permite as portas do Sunshine (`instalar-streaming.sh` as abre). |
| O Moonlight mostra a imagem preta | O PC precisa de uma saída de vídeo ativa: conecte um monitor, um adaptador HDMI “dummy” ou uma tela virtual. Confira também a permissão de captura (`instalar-streaming.sh` a concede). |
| Um clipe não toca na galeria | Use “Ver no player”. Algumas versões do Qt WebEngine não incluem o codec H.264. |
| A combinação de clipe não faz nada | Os clipes só são gravados com um jogo aberto pelo Estante X e com o gpu-screen-recorder instalado. |
| O controle remoto não abre no celular | Confira se os dois estão na mesma rede e se o firewall permite a porta escolhida. |
| Esqueci o PIN de um perfil | Com o Estante X fechado, deixe vazios `"pin"` e `"sal"` desse perfil em `~/.config/estante-x/perfiles.json`. |
| As conquistas do Steam não aparecem | Confira a chave e se seu perfil do Steam mostra os detalhes de jogo como públicos. |
| O vídeo de fundo não aparece | Use arquivos WebM (VP9 ou AV1); algumas versões do Qt WebEngine não incluem H.264. O trailer do Steam é salvo em AV1. |
| Textos em chinês, japonês, hindi ou árabe aparecem como quadrados | Instale `noto-fonts` e `noto-fonts-cjk` (`fonts-noto-core` e `fonts-noto-cjk` no Debian). |
| O aplicativo do controle remoto não encontra o PC | Verifique se o controle remoto está ativado e libere no firewall do PC a porta 8764/UDP e a do controle remoto (8765/TCP por padrão). Você também pode digitar o endereço. |
| O Windows avisa que o instalador não é confiável | O instalador não é assinado. Clique em **Mais informações > Executar assim mesmo**. |
| No Windows os clipes não são gravados | Instale o ffmpeg (`winget install ffmpeg`) e reinicie o Estante X. |
| A estante não se move com fluidez | Pressione F3 para ver se a placa de vídeo é usada e siga os passos de “Desempenho e modo leve”. |
| Os jogos salvos de um jogo não são copiados | Instale o PyYAML (`python-yaml`) e, se o jogo não estiver na lista do Ludusavi, indique a pasta em Editar > Jogos salvos. |
| A sincronização não encontra o outro computador | Use o mesmo código nos dois e libere no firewall a porta do controle remoto (8765/TCP) e a 8764/UDP. |
| O Discord não mostra o jogo | O Discord precisa estar aberto no mesmo PC (a versão Flatpak também funciona) e o ID do aplicativo precisa estar certo. |
| A interface está pequena ou grande demais | Mude a escala em Configurações > Aparência. |

## Licença

O Estante X é distribuído sob a [licença MIT](../LICENSE). Você pode usá-lo, modificá-lo e redistribuí-lo livremente, mantendo o aviso de copyright.

O desenho do controle no logo vem do [SVG Repo](https://www.svgrepo.com/) («game controller gaming»).
