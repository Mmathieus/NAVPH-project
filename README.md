<div align="center">
  <img src="MeineMine/Assets/Sprites/Icons/GameIcon.png" width="128" alt="Krompáč, ikona hry Meine Mine">
  <h1><img src="docs/readme/title.png" width="416" alt="Meine Mine"></h1>
  <h3>2D ťažobná hra, kde protivníkom je samotná baňa.</h3>
  <h3><a href="https://github.com/Mmathieus/NAVPH-project/releases/latest/download/MeineMine.zip">Stiahnuť pre Windows</a></h3>
  <p><a href="docs/gdd/out/main.pdf">Návrh hry (GDD)</a></p>
  <img src="docs/readme/surface.png" width="640" alt="Povrch so skladom, haldou, tabuľou zákaziek a obchodom">
</div>

## O hre

Hra je o baníkovi, ktorý ťaží v podzemí suroviny, plní nimi zákazky a zo zárobku kupuje lepšie náradie, svetlo a dopravcov.
Čím hlbšie kope, tým cennejšie rudy nájde, ale hornina je tvrdšia a cesta na povrch dlhšia.
Po splnení všetkých 11 zákaziek je hra úspešne dohraná.

Kopať sa dá kdekoľvek, baňa má tri hrozby:

| Hrozba | Následok                         | Obrana         |
|--------|----------------------------------|----------------|
| Strop  | bez opory praská, potom sa zrúti | výstuž         |
| Tma    | skryje rudu, praskliny aj šachty | lampa, fakľa   |
| Pád    | nad 4 bloky zraní                | schody, rebrík |

Každá hra má nový svet a neukladá sa.

<p align="center">
  <img src="docs/readme/collapse.gif" width="49%" alt="Praskajúci strop sa zrúti tesne vedľa baníka na rebríku">
  <img src="docs/readme/shop.png" width="49%" alt="Obchod s vylepšeniami a zásobami">
</p>

## Ako si zahrať

Windows 10 alebo 11, bez inštalácie.

**1.** Stiahni [MeineMine.zip](https://github.com/Mmathieus/NAVPH-project/releases/latest/download/MeineMine.zip)

**2.** Rozbaľ ho a spusti `Meine Mine.exe`

**3.** Ak sa ukáže modré okno Windows: *More info > Run anyway*

## Ovládanie

| Akcia                 | Klávesa                   |
|-----------------------|---------------------------|
| Chôdza                | <kbd>A</kbd> <kbd>D</kbd> |
| Lezenie po rebríku    | <kbd>W</kbd> <kbd>S</kbd> |
| Kopanie               | ľavé tlačidlo             |
| Výstuž                | pravé tlačidlo            |
| Fakľa                 | <kbd>F</kbd>              |
| Rebrík                | <kbd>R</kbd>              |
| Lekárnička            | <kbd>Q</kbd>              |
| Sklad, tabuľa, obchod | <kbd>E</kbd>              |
| Odvoz koša dopravcom  | <kbd>C</kbd>              |
| Pauza                 | <kbd>Esc</kbd>            |

## Projekt v Unity

**1.** Nainštaluj [Unity 6000.6.2f1](https://unity.com/releases/editor/whats-new/6000.6.2f1) cez Unity Hub

**2.** Naklonuj repo:

```
git clone https://github.com/Mmathieus/NAVPH-project.git
```

**3.** V Unity Hub: *Add > Add project from disk* > `NAVPH-project/MeineMine`

**4.** Otvor scénu `Assets/Scenes/MainMenu.unity` a stlač Play

**Build:** *File > Build Profiles > Windows > Switch Profile* (iba prvýkrát) *> Build*

---

<div align="center">
  <p>
    <strong>Matúš Totcimak, Tomáš Ján Černega</strong><br>
    <em>Návrh a vývoj počítačových hier, FIIT STU, 2026</em>
  </p>
  <p>Prevzaté písmo, zvuky a hudba: <a href="CREDITS.md">CREDITS.md</a></p>
</div>
