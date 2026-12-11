# Apodix

[![CI](https://github.com/NikosLefakis/apodix/actions/workflows/ci.yml/badge.svg)](https://github.com/NikosLefakis/apodix/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-2447F5.svg)](LICENSE)
[![Landing page](https://img.shields.io/badge/site-nikoslefakis.github.io%2Fapodix-101A33.svg)](https://nikoslefakis.github.io/apodix/)

[English](README.md) · Ελληνικά

> Το «τελείωσα» δεν είναι απόδειξη.

Το Apodix ελέγχει τη δουλειά που ο AI coding agent σου λέει ότι τελείωσε. Για κάθε κριτήριο αποδοχής
(acceptance criterion) δίνει μία από τρεις κρίσεις:

- **Proven** (αποδεδειγμένο): τα συνδεδεμένα tests περνούν, και αποτυγχάνουν όταν το Apodix χαλάσει επίτηδες τον
  αντίστοιχο κώδικα.
- **Unproven** (μη αποδεδειγμένο): υπάρχουν tests, αλλά περνούν ακόμα κι όταν ο κώδικας είναι χαλασμένος.
- **Missing** (λείπει): κανένα test δεν είναι συνδεδεμένο με την απαίτηση.

![Το Apodix ελέγχει το demo cart: 1 από 3 κριτήρια αποδεδειγμένα, άρα η δουλειά δεν έχει τελειώσει](https://raw.githubusercontent.com/NikosLefakis/apodix/main/docs/demo.svg)

**Η έκδοση 0.1.1 κυκλοφόρησε** στο [PyPI](https://pypi.org/project/apodix/) και στο [MCP Registry](https://registry.modelcontextprotocol.io/v0.1/servers?search=io.github.NikosLefakis%2Fapodix). Είναι επίσης καταχωρισμένο στο [mcprush](https://mcprush.com/nikoslefakis/apodix-mcp), έναν κατάλογο MCP τρίτου. Μόνο Python + pytest. Περίμενε ατέλειες: δες τους
[Γνωστούς περιορισμούς](#γνωστοί-περιορισμοί).

## Δοκίμασέ το

Εγκατέστησέ το στο περιβάλλον του Python project που θέλεις να ελέγξεις (Python 3.10 ή νεότερο):

```bash
python -m pip install apodix
apodix init            # φτιάχνει ένα αρχικό criteria.md και τυπώνει τα επόμενα βήματα
apodix verify .        # exit code 0 όταν κάθε κριτήριο είναι proven, αλλιώς 1
```

Για να δεις πρώτα τις κρίσεις στα demos που συνοδεύουν το repository, κάνε clone:

```bash
git clone https://github.com/NikosLefakis/apodix && cd apodix
python3 -m venv .venv && .venv/bin/python -m pip install apodix    # Windows: py -3.12 -m venv .venv, μετά .venv\Scripts\python -m pip install apodix
.venv/bin/apodix verify demo/cart        # 1 από 3 proven. Δεν έχει τελειώσει.   (exit code 1)
.venv/bin/apodix verify demo/cart_fixed  # 3 από 3 proven. Τελείωσε.             (exit code 0)
```

Στα Windows οι εντολές είναι `.venv\Scripts\apodix verify demo\cart` και `demo\cart_fixed`.

Το πρώτο demo είναι ένας agent που είπε «και οι 3 απαιτήσεις έτοιμες, 12 tests περνούν». Το δεύτερο είναι το ίδιο project
αφού τα κενά επιστράφηκαν και διορθώθηκαν. Άλλες μορφές εξόδου: `--format md` (σχόλιο pull request) και
`--format json`. Τα δικά του tests τρέχουν με `python -m pytest` (περίπου ένα λεπτό, τρέχουν τα demos ολόκληρα).

## Πώς δουλεύει

1. Διαβάζει κριτήρια από το `criteria.md` (`- R1: Παραγγελίες πάνω από 100 παίρνουν έκπτωση 10%`).
2. Βρίσκει τα tests που συνδέονται με κάθε ID μέσω marker: `@pytest.mark.covers("R1")`.
3. Τρέχει αυτά τα tests μία φορά και καταγράφει ποιες γραμμές κώδικα του project εκτελέστηκαν **ενώ έτρεχαν τα
   tests** (όχι κατά το import), και πόσες κλήσεις μακριά από το test βρίσκεται κάθε γραμμή.
4. Χαλάει αυτές τις γραμμές, μία μικρή αλλαγή τη φορά, σε προσωρινό αντίγραφο (`>` σε `>=`, σταθερές, συνθήκες που
   γίνονται πάντα αληθείς ή ψευδείς, `and` με `or`, χαμένο `not`, τιμές επιστροφής που γίνονται 0) και ξανατρέχει τα
   tests για κάθε παραλλαγή. Το αντίγραφο μπαίνει πρώτο στο import path, άρα και projects που είναι εγκατεστημένα σε
   editable mode ελέγχονται πάνω στον αλλαγμένο κώδικα. Μια αλλαγή που τα tests δεν έκαναν import, ή της οποίας η
   εκτέλεση έκανε timeout ή δεν ξεκίνησε, αναφέρεται ως «δεν δοκιμάστηκε», ποτέ ως «πιάστηκε» και ποτέ ως «επιβίωσε».
5. Βαθμολογεί το κριτήριο με βάρη. Μια αλλαγή σε κώδικα που το test καλεί απευθείας μετράει πλήρως, μία κλήση πιο
   βαθιά μετράει μισή, κ.ο.κ. Μια αλλαγή μέσα σε συνάρτηση της οποίας το όνομα έχει κοινή λέξη με το κριτήριο μετράει
   τρεις φορές περισσότερο. Ένα κριτήριο είναι **proven** όταν πιάνεται τουλάχιστον το 60% του βάρους (το
   `--min-score` το αλλάζει).
6. Ένα κριτήριο χρειάζεται επίσης τουλάχιστον 15% του βάρους να πιάνεται από **αποτυχημένο assertion**. Μια αλλαγή
   μπορεί να πιαστεί επειδή ένα test πρόσεξε λάθος αποτέλεσμα, ή απλώς επειδή ο αλλαγμένος κώδικας έκανε crash· tests
   που τρέχουν τον κώδικα χωρίς να ελέγχουν τίποτα μπορούν να πετύχουν το δεύτερο. Η αναφορά λέει πόσες από τις
   πιασμένες αλλαγές ήταν μόνο crash.

Η κρίση βγαίνει από εκτέλεση κώδικα, ποτέ από γνώμη μοντέλου.

### Πες του ποιες συναρτήσεις αφορά ένα κριτήριο

Από προεπιλογή το Apodix μαντεύει από το βάθος κλήσεων και τα ονόματα συναρτήσεων. Σε πραγματικό project η εικασία
αυτή είναι συχνά θορυβώδης (χαλάει και κώδικας από τον οποίο τα tests απλώς περνούν). Για να φύγει η εικασία, γράψε
τις συναρτήσεις στο τέλος του κριτηρίου και αλλάζουν μόνο αυτές. Η αναφορά δείχνει πάντα αυτό το πεδίο, ώστε να το
ελέγξει όποιος κάνει review:

```
- R1: η αύξηση του major μηδενίζει minor και patch [in: bump_major]
- R2: παραγγελίες πάνω από 100 παίρνουν έκπτωση 10% [in: cart_total, Cart.total]
```

Ένα μη αποδεδειγμένο κριτήριο μπορεί να έρθει με *υπόδειξη* (hint) που ονομάζει μια συνάρτηση που φαίνεται σωστή.
Βρίσκεται από επικάλυψη λέξεων με το κριτήριο, οπότε έλεγξέ την πριν τη χρησιμοποιήσεις.

### Σύνδεσε tests με κριτήρια χωρίς να τα σημειώνεις όλα με το χέρι

```bash
.venv/bin/apodix suggest demo/cart                  # λίστα πιθανών tests ανά κριτήριο (ταίριασμα λέξεων, χωρίς μοντέλο)
.venv/bin/apodix suggest . --apply --apply-min 0.5   # γράφει τους ισχυρότερους markers στα test αρχεία, μετά δες το diff
```

Η πρώτη πρόταση δεν είναι πάντα η σωστή (στο python-semver ήταν λάθος και στα τρία κριτήρια που δοκιμάστηκαν, και το
σωστό test ήταν στις πρώτες πέντε). Αντιμετώπισε το αποτέλεσμα ως λίστα προς έλεγχο.

### Κλείδωσε τα κριτήρια

```bash
.venv/bin/apodix lock demo/cart     # γράφει το criteria.lock, κάνε commit
```

Όταν υπάρχει `criteria.lock`, το `apodix verify` απαντά «δεν έχει τελειώσει» αν ένα κριτήριο ξαναδιατυπώθηκε,
προστέθηκε, αφαιρέθηκε ή στένεψε με `[in: ...]`, ακόμα κι αν όλα τα tests είναι πράσινα, και λέει ποιο. Αν τα άλλαξες
σκόπιμα, τρέξε ξανά `apodix lock` και η αλλαγή φαίνεται στο diff. Κάνει μια σιωπηλή αλλαγή ορατή σε όποιον κάνει
review ή στο CI. Δεν εμποδίζει έναν agent με shell να τρέξει ο ίδιος `apodix lock`, γι' αυτό ο MCP server δεν έχει
εργαλείο lock.

### Έλεγξε κάθε pull request (GitHub Action)

```yaml
# .github/workflows/apodix.yml
on: pull_request
permissions:
  contents: read
  pull-requests: write      # επιτρέπει στο action να γράφει και να ενημερώνει το σχόλιό του
jobs:
  apodix:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - run: python -m pip install -r requirements.txt   # τα δικά σου dependencies και το pytest
      - uses: NikosLefakis/apodix@v0.1.1
        with:
          project: .
```

Το action εγκαθιστά το Apodix από αυτό το repository, τρέχει `apodix verify` με το `python` που χρησιμοποιούν τα
προηγούμενα βήματά σου (δεν αλλάζει Python αν δεν δώσεις `python-version`), γράφει την αναφορά στο job summary και
κρατά **ένα** σχόλιο στο pull request ενημερωμένο (το ενημερώνει αντί να προσθέτει νέο σε κάθε push). Το job αποτυγχάνει
όταν η δουλειά δεν έχει τελειώσει· με `fail-on-unproven: "false"` απλώς αναφέρει. Άλλα inputs: `criteria`,
`min-score`, `max-mutants`, `python-version`, `comment`. Τα pull requests από forks έχουν token μόνο για ανάγνωση, οπότε
εκεί η αναφορά μένει στο job summary. Τα dependencies του project πρέπει να είναι ήδη εγκατεστημένα: το action
εγκαθιστά μόνο το Apodix και το pytest. Δεν είναι στο Marketplace. Χρησιμοποίησε το διαθέσιμο tag `@v0.1.1` ή κλείδωσε ένα πλήρες commit SHA για επαναλήψιμα builds. Έχει δοκιμαστεί με stub του GitHub CLI και στο
demo cart τοπικά, όχι ακόμα σε πραγματικό runner.

### Άσε τον agent να ελέγχει τη δική του δουλειά (MCP)

```bash
claude mcp add apodix -- apodix mcp
```

Δίνει στον agent δύο εργαλεία: `verify_done` (τρέχει τον έλεγχο και απαντά `DONE`, `DONE, WITH WEAK SPOTS` ή
`NOT DONE YET`, με την αναφορά) και `suggest_tests`. Το `DONE, WITH WEAK SPOTS` σημαίνει ότι κάθε κριτήριο ξεπέρασε
το όριο αλλά ένα μόλις και μετά βίας (κάτω από 80% του βάρους), και απαριθμεί ό,τι τα tests δεν πρόσεξαν. Το `min_score`
ανεβάζει το όριο. Η περιγραφή του εργαλείου λέει στον agent να ελέγχει ένα hint πριν προσθέσει `[in: ...]`, και να μην
ξαναδιατυπώνει, αφαιρεί ή στενεύει ποτέ ένα κριτήριο για να πάρει καλύτερη κρίση. Ο server μιλά MCP πάνω από stdio
χωρίς επιπλέον πακέτο.

Έχει τρέξει μία φορά μέσα στο Claude Code Desktop και μέσω σεναρίου stdio σε πραγματικό project (δες
`docs/RESEARCH.md`)· δεν χρησιμοποιείται ακόμα καθημερινά. Ένας έλεγχος μπορεί να πάρει από δευτερόλεπτα έως λεπτά·
χαμήλωσε το `max_mutants` (προεπιλογή 60 για τον agent) αν ο client κάνει timeout. Το repository περιέχει το `server.json`
που χρειάζεται το MCP Registry· ο server είναι δημοσιευμένος ως `io.github.NikosLefakis/apodix`.

### Μάθε τη ροή στον agent (skill)

Το `skills/apodix/SKILL.md` είναι agent skill που εξηγεί τη ροή: πότε καλείται το `verify_done`, πώς διορθώνεται κάθε κρίση, και οι κανόνες που ο agent δεν επιτρέπεται να παραβιάσει (να μην ξαναδιατυπώνει, αφαιρεί ή στενεύει κριτήριο, να μην τρέχει `apodix lock`, να μην αδυνατίζει test). Αντίγραψε τον φάκελο στο `~/.claude/skills/apodix/` (ή στο `.claude/skills/apodix/` ενός project).

## Γνωστοί περιορισμοί

- Η σύνδεση χρειάζεται marker. Το `apodix suggest` βοηθά, αλλά είναι ταίριασμα λέξεων: έλεγξε ό,τι γράφει.
- Μόνο Python και pytest. Συναρτήσεις επιπέδου module και μέθοδοι, όχι οπτικοί ή async έλεγχοι.
- Μια παραλλαγή που επιβίωσε δεν είναι πάντα bug. Κάποιες αλλαγές δεν αλλάζουν τη συμπεριφορά, άρα το «unproven»
  σημαίνει «κανένα test δεν θα το πρόσεχε», όχι «λάθος». Η αναφορά απαριθμεί όσες επιβίωσαν, πρώτα ο πιο κοντινός κώδικας.
- Το όριο 60% και τα βάρη είναι αφετηρία, όχι βαθμονόμηση. Σε 12 κριτήρια από 3 projects, tests χωρίς assertions
  πήραν το πολύ 50% και τα πραγματικά τουλάχιστον 58%, άρα το όριο είναι πάνω από την πρώτη ομάδα και κάτω από
  τους περισσότερους της δεύτερης. Τα κριτήρια και οι συνδέσεις γράφτηκαν από τον δημιουργό. Δες `docs/RESEARCH.md`.
- Ένα test που εκτελεί πολύ άσχετο κώδικα (μεγάλο setup, wrapper για deprecation) μειώνει το score. Σε πραγματικό
  project αυτό έκανε τη διαφορά ανάμεσα σε 0 από 3 και 3 από 3 proven. Όρισε τις συναρτήσεις με `[in: ...]`.
- Η κρίση εμπιστεύεται αρχεία που ο agent μπορεί να αλλάξει (κριτήρια, markers, `[in: ...]`). Το κλείδωμα των
  κριτηρίων και η ανάγνωση του diff καλύπτουν ένα μέρος, όχι όλα.
- Ταχύτητα: κάθε αλλαγή τρέχει τα tests σε νέα διεργασία. Το `--max-mutants` (προεπιλογή 150) κρατά πρώτες τις
  αλλαγές κοντά στα tests και απλώνει τις υπόλοιπες. Οι εκτελέσεις που μετρήθηκαν ως τώρα πήραν από 5 δευτερόλεπτα
  έως λίγα λεπτά.

## Ασφάλεια

- Το Apodix **τρέχει τον κώδικα του project**: το pytest κάνει import το `conftest.py` και τα modules σου, στον φάκελο
  που του δείχνεις (και όταν ο agent δίνει `project` στο εργαλείο MCP). Τρέξ' το μόνο σε projects που εμπιστεύεσαι.
- Οι έλεγχοι τρέχουν σε προσωρινά αντίγραφα του project (ολόκληρος ο φάκελος, εκτός από `.git`, virtual environments
  και φακέλους build), που διαγράφονται μετά. Ένα αρχείο `.env` του project αντιγράφεται κι αυτό.
- Η κρίση εμπιστεύεται αρχεία που ο agent μπορεί να αλλάξει: `criteria.md`, τους markers `covers` και το `[in: ...]`.
  Κλείδωσε τα κριτήρια (δες παραπάνω) ώστε οι αλλαγές τους να επισημαίνονται. Οι markers δεν κλειδώνονται, οπότε
  έλεγξέ τους στο diff.
- Μια αλλαγή της οποίας τα tests έκαναν timeout ή δεν ξεκίνησαν δεν μετράει ποτέ ως πιασμένη.
- Για αναφορά ευπάθειας δες το [SECURITY.md](SECURITY.md).

## Δομή

- `src/apodix/` το εργαλείο: `criteria`, `lock`, `link`, `suggest`, `words`, `mutate`, `linecov`, `plugin`, `runner`, `verify`, `report`, `mcp`, `cli`
- `demo/cart/` έκπτωση καλαθιού όπου ο ισχυρισμός «τελείωσα» του agent δεν στέκει
- `demo/cart_fixed/` το ίδιο project αφού διορθώθηκαν τα κενά
- `tests/` tests για το ίδιο το Apodix
- `action.yml` και `action_scripts/` το GitHub Action, `skills/apodix/` το agent skill
- `server.json` η περιγραφή για το MCP Registry, `.github/workflows/release.yml` το workflow δημοσίευσης στο PyPI
- `.github/` CI (Linux και Windows σε Python 3.10 και 3.12, macOS σε 3.12 ως μη αποκλειστικός έλεγχος), templates για issues και PR, deploy της landing page
- `docs/demo.svg` το κινούμενο demo παραπάνω, ξαναχτίζεται από την πραγματική έξοδο με `python tools/make_demo_svg.py`
- `tools/calibrate.py` το harness πίσω από τις σημειώσεις βαθμονόμησης (τρέχ' το σε ένα project τη φορά)
- `site/index.html` η landing page, `brand/` λογότυπο και οδηγός brand, `docs/RESEARCH.md` σημειώσεις αγοράς και βαθμονόμησης
- `CHANGELOG.md`, `SECURITY.md`, `CONTRIBUTING.md` στη ρίζα, `docs/RELEASING.md` η λίστα βημάτων για release (όλα στα αγγλικά)

## Συνεισφορά

Δες το [CONTRIBUTING.md](CONTRIBUTING.md) (στα αγγλικά). Ο ένας κανόνας: η κρίση πρέπει να βγαίνει από εκτέλεση
κώδικα, ποτέ από γνώμη μοντέλου.

## Άδεια

[MIT](LICENSE). Ο πυρήνας μένει MIT. Οι συνεισφορές γίνονται δεκτές με την ίδια άδεια, με sign-off σε κάθε commit
(δες CONTRIBUTING.md).

## Όνομα

*ἀπόδειξις* (apódeixis) στα αρχαία ελληνικά σημαίνει «απόδειξη, επίδειξη». Έλεγχος 2026-12-09: το `apodix` είναι
ελεύθερο στο PyPI. Έλεγχος 2026-10-23: ελεύθερο στο npm, το `apodix.dev` δεν είχε DNS record, τα `apodix.io` και
`apodix.com` ήταν πιασμένα. Δεν έχει γίνει αναζήτηση εμπορικού σήματος.

## Brand και landing page

Το `brand/index.html` είναι ο οδηγός brand. Το σήμα είναι ένα τρίγωνο Reuleaux (Ευκλείδης I.1, χτισμένο από κύκλους)
που κρατά το τετράγωνο του τέλους της απόδειξης. Το `site/` είναι απλό HTML, CSS και JS χωρίς build
(`site/index.html`, `css/style.css`, `js/main.js`, `assets/`). Η σελίδα είναι στα αγγλικά και στα ελληνικά: τα
αγγλικά στο HTML, τα ελληνικά στο `js/i18n.js`, και ο διακόπτης EN/ΕΛ θυμάται την επιλογή (δουλεύει και το
`?lang=el`). Δες την με `python3 -m http.server 5173 --directory site` και άνοιξε http://localhost:5173. Έχει τρεις
στιγμές που κινούνται με το scroll (καρφωμένο τερματικό «Πώς δουλεύει», μια κατασκευή που σχεδιάζεται μόνη της, ένα
τετράγωνο κλεισίματος). Το τερματικό στη σελίδα δείχνει την πραγματική έξοδο του `apodix verify demo/cart`.
