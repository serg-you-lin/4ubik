PPO30

Semplice, shuffle=50, niente premio per done, se non completa -1, 500k iterazioni, 500 maxmosse, standard n_steps e learning rate.

PPO32

Shuffle=3 premio done +10, malus non risolto -5, 500k iterazioni, 500 maxmosse, standard n_steps e learning rate.


PPO34

Shuffle=3 premio done +10, malus non risolto -5, premio piccolo se prev_correct > prev_prev_çcorrect, 
500k iterazioni, 500 maxmosse, standard n_steps e learning rate.


PPO40

Shuffle=3 premio done +10, malus non risolto -5, premio piccolo se prev_correct > prev_prev_çcorrect, 
500k iterazioni, 500 maxmosse, standard n_steps, learning rate = 0.0001.



Moduli:
RubikCubeEnvGym_3 --> Ultimo env che ho utilizzato
RubikCubeEnvGym_3 --> Implementato dense per facce e croci, ma non credo vada bene, diventa ecg piatto.
TrainAgent  --> Ambiente semplice di train che ho utilizzato fino ad ora
TestAgent   --> Modulo semplice per testare i modelli, con il visualizzatore.
PlotAgent   --> proto modulo per plottare i valori che mi interessano, tutto fuorchè pronto. andrebbe importato in trai agent.