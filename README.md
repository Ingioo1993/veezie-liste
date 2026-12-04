# Aggregatore di liste Veezie.st

Prima di pubblicare: controllare che ogni fonte in `sources.txt` sia autorizzata alla distribuzione e rimuovere quelle non autorizzate. Non inserire URL privati o token. Le otto fonti candidate sono quelle citate nella conversazione; la loro disponibilità e compatibilità non sono state confermate in questa esecuzione.

## Installazione

1. Creare un repository pubblico GitHub, ad esempio `veezie-liste`.
2. Estrarre lo ZIP e caricare tutti i file, compresa la directory nascosta `.github` (tramite git oppure creando `.github/workflows/update.yml` dall'interfaccia GitHub).
3. Nella scheda Actions, selezionare **Aggiorna lista Veezie** e poi **Run workflow**. Se necessario, abilitare Actions e consentire la scrittura al workflow.
4. Dopo la prima esecuzione riuscita, aprire `lista_unificata.txt`, selezionare Raw e copiare il relativo URL. Esempio: `https://raw.githubusercontent.com/UTENTE/veezie-liste/main/lista_unificata.txt`.
5. In Veezie.st, impostare questo URL come lista automatica.

## Funzionamento

Ogni sei ore (al minuto 17, UTC), il workflow scarica le fonti, elimina URL duplicati e pubblica il risultato. Gli errori temporanei non cancellano l'ultima copia valida della singola fonte. Il report JSON indica quante righe sono state lette e quali fonti hanno avuto errori. Gli URL dei canali non vengono visitati né verificati per compatibilità o diritti. La cache resta pubblica nel repository e può contenere indirizzi obsoleti; rimuovere manualmente i file cache se necessario. GitHub può ritardare le esecuzioni o disattivare la pianificazione dopo 60 giorni di inattività di un repository pubblico. Il repository non è stato creato da ChatGPT.
