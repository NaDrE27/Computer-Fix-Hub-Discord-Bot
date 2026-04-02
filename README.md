# Computer Fix Hub Discord Bot V1.0 by NaDrE27

Un bot de Discord modular construit în Python (folosind Cogs) pentru gestionarea reputației, a tranzacțiilor și a review-urilor utilizatorilor de pe server.

## Funcționalități

* **Sistem de review-uri:** Adăugare, vizualizare și ștergere recenzii (pentru vânzări/cumpărări).
* **Paginare interactivă:** Interfață cu butoane (Views) pentru utilizatorii cu multe review-uri.
* **Clasament:** Top utilizatori pe server calculat în funcție de numărul și media recenziilor.
* **Poziția în clasament:** Afișarea locului exact pe server direct în profilul de recenzii al utilizatorului.
* **Notificări DM:** Alerte automate trimise utilizatorilor când primesc o recenzie nouă.
* **Misc:** Sistem de propuneri cu mesaj embeded si butoane de vot interactive.
* **Protecție:** Sistem de cooldown și limitări anti-spam (vechime cont, timp petrecut pe server).
* **Logs & Admin:** Configurare canal de log-uri și permisiuni personalizate pentru roluri.
* **Bază de date:** Stocare eficientă folosind SQLite (`aiosqlite`) cu indecși pentru optimizare.

## Instalare și Configurare

1. **Clonează repository-ul:**
   ```bash
   git clone [https://github.com/NaDrE27/Computer-Fix-Hub-Discord-Bot.git](https://github.com/NaDrE27/Computer-Fix-Hub-Discord-Bot.git)
   cd Computer-Fix-Hub-Discord-Bot
   ```

2. **Instalează dependențele:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configurarea variabilelor de mediu (.env):**
   * Botul folosește un fișier `.env` pentru a asigura confidențialitatea datelor sensibile (precum token-ul).
   * În folderul principal al proiectului, găsește fișierul `.env.example`.
   * Redenumește acest fișier în `.env` (sau creează tu un fișier nou exact cu numele `.env` și copiază conținutul din `.env.example`).
   * Deschide fișierul `.env` și înlocuiește valoarea cu token-ul tău real obținut de pe Discord Developer Portal.
   * *Notă: Fișierul `.env` este listat în `.gitignore`, deci nu va fi încărcat niciodată public pe GitHub.*

4. **Pornirea botului:**
   ```bash
   python main.py
   ```