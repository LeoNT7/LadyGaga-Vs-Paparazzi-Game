# Lady Gaga vs Paparazzi Game 🎤📸

Demo de jogo 2D desenvolvido em **Python** com **Pygame** para a disciplina de **Linguagem de Programação Aplicada**.

O projeto apresenta uma fase jogável inspirada em uma perseguição de paparazzi, com cenário em parallax, personagem animada, inimigos, ataques, vida, pontuação, timer, menu e condições de vitória/derrota.

## 🎮 Sobre o jogo

Em **Lady Gaga vs Paparazzi Game**, a personagem principal precisa sobreviver aos paparazzi que aparecem na fase tentando tirar fotos e causar dano.

A Lady Gaga pode se mover, pular e atacar arremessando um Grammy contra os inimigos.

## ✅ Funcionalidades

* Jogo 2D com Pygame
* Menu inicial funcional
* Tela de score
* Cenário com parallax
* Chão com tileset
* Personagem animada
* Inimigos paparazzi
* Ataque com projétil
* Sistema de vida
* Sistema de pontuação
* Timer da fase
* Condição de vitória
* Condição de derrota
* Músicas e efeitos sonoros
* Build para Windows com assets

## 🕹️ Controles

| Tecla | Ação                |
| ----- | ------------------- |
| A     | Mover para esquerda |
| D     | Mover para direita  |
| Space | Pular               |
| Enter | Atacar              |
| ESC   | Voltar/Sair         |

## 🛠️ Tecnologias utilizadas

* Python
* Pygame
* PyInstaller

## 📁 Estrutura do projeto

```text
LadyGaga-Vs-Paparazzi-Game/
├── assets/
│   ├── background/
│   ├── effects/
│   ├── enemy/
│   ├── player/
│   ├── sounds/
│   └── ui/
│
├── code/
│   ├── AudioManager.py
│   ├── Const.py
│   ├── Enemy.py
│   ├── Game.py
│   ├── Ground.py
│   ├── HUD.py
│   ├── Menu.py
│   ├── Parallax.py
│   ├── Player.py
│   ├── Projectile.py
│   ├── ScoreManager.py
│   └── main.py
│
├── run.py
├── requirements.txt
└── README.md
```

## ▶️ Como executar o projeto

### 1. Clone o repositório

```bash
git clone https://github.com/LeoNT7/LadyGaga-Vs-Paparazzi-Game.git
```

Entre na pasta do projeto:

```bash
cd LadyGaga-Vs-Paparazzi-Game
```

### 2. Crie um ambiente virtual

```bash
python -m venv .venv
```

Ative o ambiente virtual no Windows:

```bash
.venv\Scripts\activate
```

### 3. Instale as dependências

```bash
pip install -r requirements.txt
```

### 4. Rode o jogo

```bash
python run.py
```

Ou:

```bash
python -m code.main
```

## 📦 Como gerar o executável para Windows

Instale o PyInstaller:

```bash
python -m pip install pyinstaller
```

Gere a build:

```bash
python -m PyInstaller --noconfirm --clean --onedir --windowed --name "LadyGagaVsPaparazzi" --add-data "assets;assets" run.py
```

O executável será gerado em:

```text
dist/LadyGagaVsPaparazzi/
```

Para entregar o projeto compilado, compacte o conteúdo dessa pasta em um arquivo `.zip`.

## 🧪 Checklist de teste

Antes da entrega, testar:

* Menu abre corretamente
* Botão Jogar inicia a fase
* Botão Score abre a tela de score
* Botão Sair fecha o jogo
* Música do menu toca
* Música da fase toca
* Lady Gaga anda, pula e ataca
* Paparazzi aparecem e atacam
* Vida diminui ao receber dano
* Pontuação aumenta ao derrotar inimigos
* Timer funciona
* Tela de vitória aparece
* Tela de derrota aparece

## 👤 Desenvolvimento

Desenvolvido por **Leo**.

Projeto acadêmico desenvolvido para fins de estudo, prática de lógica de programação, organização de código, uso de assets, animações, colisões e criação de jogos 2D com Python/Pygame.

## ⚠️ Observação

Este projeto foi criado exclusivamente para fins educacionais.
