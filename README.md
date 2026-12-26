# XFOIL Studio

Interface gráfica, em português, para o XFOIL 6.99. Versão 1.2, para Windows.

*A Portuguese-language Windows GUI for XFOIL 6.99: operating points, polars, geometry editing, inverse design and the full original console. All results come from the unmodified `xfoil.exe`, which is not included here; `obter_programas.py` downloads it from the official MIT page.*

![NACA 4412 a 4°: pressão, camada limite e ângulo de ataque](docs/ponto.png)

![Polares de um perfil direito e invertido](docs/polares.png)

## O que faz

- **Ponto:** força, resistência, pressão e camada limite a um ângulo ou a um CL.
- **Polares:** muitos ângulos e vários Reynolds de uma vez, para comparar perfis.
- **Geometria:** flap, espessura, flecha, inverter o perfil, ou arrastar o contorno com o rato.
- **Projeto inverso:** desenhas a velocidade na superfície e o XFOIL encontra a forma.
- **Consola XFOIL:** o programa original, para qualquer comando.

## Como correr

Precisas do [Python 3.12](https://www.python.org/downloads/) em Windows de 64 bits.

```
git clone https://github.com/diogofilipe3/xfoil-studio.git
cd xfoil-studio
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python obter_programas.py
python app/run.py
```

O `obter_programas.py` descarrega o XFOIL dos sites oficiais e confere cada ficheiro antes de o usar. Os programas de cálculo **não estão neste repositório**.

Para fazer um `.exe`, usa `bash build.sh <pasta de trabalho>` (Git Bash).

## Limites

- É um cálculo 2D de um só perfil: não conta com as pontas da asa, o chão ou outros perfis.
- Há ângulos em que o XFOIL não converge, sobretudo perto da perda. A aplicação avisa.
- Só foi testada num computador, com Windows 11.

## Testes

```
python tests/t_engine.py
python tests/t_ui.py project
```

O `t_pacote.py` testa o `.zip` final.

## Licença

Copyright (C) 2026 diogofilipe3

Software livre: podes usá-lo, mudá-lo e partilhá-lo nos termos da [GNU GPL 3 ou posterior](LICENSE). Vem sem qualquer garantia.

Os programas de cálculo e as bibliotecas são de outros autores e mantêm as licenças deles: ver [TERCEIROS.md](TERCEIROS.md). Este projeto é independente: não é feito nem aprovado pelos autores do XFOIL.

Feito com a ajuda do Claude, da Anthropic.
