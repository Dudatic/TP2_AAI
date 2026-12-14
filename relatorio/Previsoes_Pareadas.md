# Previsão nas mesmas trajetórias

Para cada precisão, reproduziu-se a partida do modelo 9 com ordem 2 e semente 11. Os dois filtros receberam exatamente as mesmas leituras e o mesmo sinal de captura. A posição real serviu apenas para contar acertos e regressos. Excluíram-se os extremos sem posição anterior ou seguinte e as transições afetadas pelo reaparecimento. Este diagnóstico usa cinco jogos já incluídos na campanha, sem os somar novamente.

| Precisão | Ordem | Passos | Máximo na célula anterior | Regresso real | Acerto futuro | Massa média no destino real |
|---:|---:|---:|---:|---:|---:|---:|
| 10% | 1 | 475 | 7.79% | 1.26% | 1.47% | 2.26% |
| 10% | 2 | 475 | 1.47% | 1.26% | 34.53% | 25.15% |
| 25% | 1 | 626 | 30.99% | 0.96% | 2.72% | 10.19% |
| 25% | 2 | 626 | 1.28% | 0.96% | 65.97% | 60.70% |
| 50% | 1 | 650 | 79.54% | 0.77% | 1.23% | 30.65% |
| 50% | 2 | 650 | 0.77% | 0.77% | 80.77% | 80.71% |
| 75% | 1 | 2353 | 94.56% | 0.25% | 0.55% | 38.93% |
| 75% | 2 | 2353 | 0.25% | 0.25% | 83.13% | 84.13% |
| 90% | 1 | 649 | 98.77% | 0.77% | 1.54% | 44.23% |
| 90% | 2 | 649 | 0.77% | 0.77% | 86.44% | 88.15% |

O máximo escolhe a primeira célula em empates. A massa média no destino permite distinguir uma previsão cujo máximo falha de uma que exclui a posição real. A comparação isola o filtro nestas trajetórias. Não estima o efeito de trocar a política que controla o Pac-Man durante a partida.
