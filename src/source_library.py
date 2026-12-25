"""Curated, source-anchored episode library for the 25 mythology categories.

This is a bounded adaptation library, not a claim that every regional or sectarian
tradition agrees. Each episode names its textual tradition and exact chapter/section
anchors. The validator must use only the supplied factual anchors. Dialogue written
for a Short is always a paraphrase unless an exact verse is separately cited.
"""
from __future__ import annotations

CATEGORIES = [
    ("ganesha", "श्री गणेश"),
    ("mahadev", "महादेव"),
    ("krishna", "श्रीकृष्ण"),
    ("rama", "श्रीराम"),
    ("hanuman", "हनुमान जी"),
    ("parvati", "माता पार्वती"),
    ("durga", "माता दुर्गा"),
    ("lakshmi", "माता लक्ष्मी"),
    ("saraswati", "माता सरस्वती"),
    ("kartikeya", "कार्तिकेय"),
    ("vishnu", "विष्णु भगवान"),
    ("narasimha", "नृसिंह भगवान"),
    ("surya", "सूर्य देव"),
    ("krishna_bala", "श्रीकृष्ण बाललीला"),
    ("shiva_parvati", "शिव-पार्वती कथाएँ"),
    ("ramayana", "रामायण"),
    ("mahabharata", "महाभारत"),
    ("bhagavad_gita", "भगवद्गीता"),
    ("shiva_purana", "शिव पुराण"),
    ("vishnu_purana", "विष्णु पुराण"),
    ("bhagavata_purana", "भागवत पुराण"),
    ("garuda_purana", "गरुड़ पुराण"),
    ("devi_bhagavata", "देवी भागवत"),
    ("samudra_manthan", "समुद्र मंथन"),
    ("devotees", "भक्तों की कथाएँ"),
]

BHAGAVATA = "https://www.wisdomlib.org/hinduism/book/the-bhagavata-purana/sitemap"
SHIVA = "https://www.wisdomlib.org/hinduism/book/shiva-purana-english"
DEVI_BHAGAVATA = "https://www.wisdomlib.org/hinduism/book/devi-bhagavata-purana"
RAMAYANA_INDEX = "https://heritage.iitk.ac.in/VRAM/section/754"
MARKANDEYA_INDEX = "https://www.wisdomlib.org/hinduism/book/the-markandeya-purana"
MAHABHARATA_INDEX = "https://sacred-texts.com/hin/maha/mahaprog.htm"


def _ref(passage: str, url: str, supports: str) -> dict:
    return {"passage": passage, "url": url, "supports": supports}


def _dossier(title: str, tradition: str, references: list[dict],
             must_preserve: list[str], forbidden: list[str],
             aliases: list[str] | None = None,
             source_note: str | None = None) -> dict:
    return {
        "title": title,
        "match_terms": [title, *(aliases or [])],
        "tradition": tradition,
        "references": references,
        "must_preserve": must_preserve,
        "forbidden_or_unsupported": forbidden,
        "source_note": source_note or (
            "Retelling of the named textual tradition. Do not present this as "
            "independent archaeological or modern historical verification."
        ),
    }


SOURCE_DOSSIERS = {
    "sudama": _dossier(
        "श्रीकृष्ण और सुदामा की मित्रता",
        "Bhagavata Purana, Tenth Skandha, chapters 10.80–10.81",
        [
            _ref("Bhagavata Purana 10.80(b)",
                 "https://www.wisdomlib.org/hinduism/book/the-bhagavata-purana/d/doc1128959.html",
                 "Sudama (called Sridaman in this translation) visits Krishna in Dvaraka with four handfuls of flattened rice; Krishna welcomes and embraces him; they recall their student days."),
            _ref("Bhagavata Purana 10.81",
                 BHAGAVATA,
                 "The parched-rice gift is received by Krishna; the story continues through Sudama's return and the changed circumstances he discovers.")
        ],
        [
            "The gift is flattened rice, not cooked rice or a bag of gold.",
            "The meeting is in Dvaraka.",
            "Sudama does not demand wealth; the changed circumstances are discovered after his return.",
            "The source tradition includes recollections of their student days."
        ],
        [
            "The rice or cloth bag turns into gold at the palace.",
            "Sudama is handed coins or treasure directly in the palace.",
            "Invented dialogue is presented as a verbatim Bhagavata quotation."
        ],
        aliases=["सुदामा", "श्रीदामा", "sudama", "sridaman", "krishna and sudama"],
        source_note="The G. V. Tagare translation notes that the Bhagavata text itself does not state the Brahmin friend's name; 'Śrīdāman' is supplied from the chapter colophon. 'Sudama' is the familiar popular name. Keep this textual distinction in metadata."
    ),
    "govardhan": _dossier(
        "श्रीकृष्ण द्वारा गोवर्धन पर्वत उठाना",
        "Bhagavata Purana, Tenth Skandha, chapters 10.24–10.27 (especially 10.25)",
        [_ref("Bhagavata Purana 10.24–10.27", BHAGAVATA,
              "Krishna redirects the Vraja community's worship toward Govardhana; Indra responds with a destructive storm; Krishna lifts the hill and shelters the cowherds and cattle; the storm ends and Indra recognises Krishna's greatness.")],
        [
            "The cowherds and their cattle shelter beneath Govardhana.",
            "Krishna lifts Govardhana with one hand in this Bhagavata account.",
            "Indra's storm ends before the community emerges."
        ],
        [
            "Hanuman or unrelated epic characters take part.",
            "Krishna uses a machine or external device.",
            "Krishna lifts the mountain with two hands in this Bhagavata account.",
            "The episode is relocated to Dvaraka or Kurukshetra."
        ],
        aliases=["गोवर्धन", "गोवर्धन पर्वत", "govardhan", "govardhana"]
    ),
    "kaliya": _dossier(
        "कालिय नाग का दमन",
        "Bhagavata Purana, Tenth Skandha, chapter 10.16",
        [_ref("Bhagavata Purana 10.16", BHAGAVATA,
              "Krishna enters the Yamuna where the serpent Kaliya has poisoned the waters; Krishna subdues Kaliya by dancing upon his hoods; Kaliya's wives pray; Krishna orders Kaliya to leave the river for Ramanaka island.")],
        ["Kaliya is subdued, not killed, in this Bhagavata account.",
         "Kaliya's wives intercede and Krishna permits him to depart."],
        ["Kaliya is slain by Krishna in this episode.",
         "The story is merged with unrelated serpent episodes."]
    ),
    "putana": _dossier(
        "पूतना का उद्धार",
        "Bhagavata Purana, Tenth Skandha, chapter 10.6",
        [_ref("Bhagavata Purana 10.6", BHAGAVATA,
              "Putana approaches the infant Krishna in the guise of a nurse with the intent to kill him; Krishna sucks her life; she falls in her immense form; the text describes her attaining liberation through contact with Krishna.")],
        ["Putana approaches in disguise and intends harm.",
         "The Bhagavata account describes her death and spiritual release."],
        ["Putana is portrayed as Krishna's biological mother.",
         "The episode is assigned to a different demon or location."]
    ),
    "damodara": _dossier(
        "माखनचोर कृष्ण और दामोदर लीला",
        "Bhagavata Purana, Tenth Skandha, chapters 10.8–10.10 (especially 10.9–10.10)",
        [_ref("Bhagavata Purana 10.8–10.10", BHAGAVATA,
              "Yashoda attempts to bind child Krishna; the rope is repeatedly short; Krishna allows himself to be bound; he later uproots the twin Arjuna trees and liberates Nalakuvara and Manigriva.")],
        ["Yashoda is the one who binds Krishna.",
         "The twin trees episode follows the binding in the Bhagavata narrative."],
        ["The rope is described as magically turning into a serpent or weapon.",
         "The twin trees are confused with the Ashvattha tree of the Gita."]
    ),
    "ganesha_birth": _dossier(
        "श्री गणेश का प्राकट्य",
        "Shiva Purana, Rudra-saṃhitā, Kumāra-khaṇḍa, chapters 13 and 15–18",
        [
            _ref("Shiva Purana, Rudra-saṃhitā, Kumāra-khaṇḍa 13",
                 "https://www.wisdomlib.org/hinduism/book/shiva-purana-english/d/doc226133.html",
                 "The chapter introduces the birth of Ganesha."),
            _ref("Shiva Purana, Rudra-saṃhitā, Kumāra-khaṇḍa 15–18", SHIVA,
                 "The following chapters narrate the conflict, restoration of Ganesha's head and his installation as chief of the ganas.")
        ],
        ["Identify this as the Shiva Purana's version.",
         "The severing and restoration of the head are separate narrative beats.",
         "The restored elephant head is part of this version."],
        ["Presenting every detail as common to all Puranic versions.",
         "Mixing in details from unrelated Ganesha birth traditions without attribution."]
    ),
    "ganesha_marriage": _dossier(
        "श्री गणेश का विवाह",
        "Shiva Purana, Rudra-saṃhitā, Kumāra-khaṇḍa, chapters 19–20",
        [_ref("Shiva Purana, Rudra-saṃhitā, Kumāra-khaṇḍa 19–20", SHIVA,
              "The cited section narrates Ganesha's marriage and its celebration. Details of spouses and sequence must follow this recension, not be blended with other regional tellings.")],
        ["Name the source recension in the story note.",
         "Do not combine mutually different marriage traditions."],
        ["Claiming one spouse/version is universal across all Hindu traditions."]
    ),
    "daksha_yajna": _dossier(
        "दक्ष यज्ञ और सती का त्याग",
        "Bhagavata Purana, Fourth Skandha, chapters 4.2–4.7; Shiva Purana, Rudra-saṃhitā, Satī-khaṇḍa, chapters 27–42",
        [
            _ref("Bhagavata Purana 4.2–4.7", BHAGAVATA,
                 "Daksha's conflict with Shiva, Sati's attendance at the sacrifice, her yogic self-sacrifice, Shiva's response, the destruction and eventual completion of the sacrifice."),
            _ref("Shiva Purana, Rudra-saṃhitā, Satī-khaṇḍa 27–42", SHIVA,
                 "A parallel Shaiva telling of Daksha's sacrifice and its aftermath; details may differ from the Bhagavata account.")
        ],
        ["Keep the selected source recension consistent.",
         "In the Bhagavata version, Sati gives up her body through yogic power.",
         "Distinguish the destruction of the sacrifice from its later restoration/completion."],
        ["Combining different versions without disclosing the blend.",
         "Inventing a verbatim speech or ritual detail."]
    ),
    "tripura": _dossier(
        "त्रिपुरासुर का अंत",
        "Shiva Purana, Rudra-saṃhitā, Yuddha-khaṇḍa, chapters 1–12",
        [_ref("Shiva Purana, Rudra-saṃhitā, Yuddha-khaṇḍa 1–12", SHIVA,
              "The gods seek Shiva's help against the three cities; the narrative describes the divine chariot and Shiva's campaign culminating in the burning of Tripura.")],
        ["The three cities and the collective threat are central to this telling.",
         "Shiva is the agent who destroys Tripura."],
        ["Replacing Shiva with another deity as the destroyer in this source version.",
         "Adding modern weapons or technology."]
    ),
    "neelkanth": _dossier(
        "समुद्र मंथन और नीलकंठ महादेव",
        "Bhagavata Purana, Eighth Skandha, chapters 8.6–8.7",
        [_ref("Bhagavata Purana 8.6–8.7", BHAGAVATA,
              "During the churning of the ocean, deadly poison appears; the gods approach Shiva; Shiva accepts the poison to protect creation. The blue-throat detail belongs to the traditional explanation of the name Nilakantha.")],
        ["The poison appears during the ocean-churning episode.",
         "Shiva accepts it to protect beings; do not turn this into an ordinary drink or feast."],
        ["Claiming Lakshmi or amrita appears before the poison in every recension.",
         "Inventing a precise medical or scientific explanation."]
    ),
    "parvati_birth": _dossier(
        "माता पार्वती का जन्म",
        "Shiva Purana, Rudra-saṃhitā, Pārvatī-khaṇḍa, chapter 6",
        [_ref("Shiva Purana, Rudra-saṃhitā, Pārvatī-khaṇḍa 6",
              "https://www.wisdomlib.org/hinduism/book/shiva-purana-english/d/doc226070.html",
              "The chapter narrates the Goddess's birth as the daughter of Himavat and Menā, in the context of the divine purpose associated with Shiva and the gods.")],
        ["Identify Himavat and Menā as Parvati's parents in this telling.",
         "Keep the source's theological framing."],
        ["Presenting this account as the only pan-Hindu account of the Goddess's manifestation."]
    ),
    "parvati_penance": _dossier(
        "माता पार्वती की तपस्या",
        "Shiva Purana, Rudra-saṃhitā, Pārvatī-khaṇḍa, chapters 21–24",
        [
            _ref("Shiva Purana, Pārvatī-khaṇḍa 22–24",
                 "https://www.wisdomlib.org/hinduism/book/shiva-purana-english/d/doc226087.html",
                 "Parvati undertakes penance for Shiva; Himavat tries to dissuade her; the gods explain the threat posed by Taraka and ask Shiva to accept Parvati."),
            _ref("Shiva Purana, Pārvatī-khaṇḍa 24",
                 "https://www.wisdomlib.org/hinduism/book/shiva-purana-english/d/doc226088.html",
                 "The gods describe Parvati's penance and Shiva's consent to the marriage.")
        ],
        ["Parvati's penance is undertaken to attain Shiva.",
         "The gods' concern about Taraka is part of the source's narrative motivation."],
        ["Inventing a contest or a test not in the cited chapters."]
    ),
    "parvati_marriage": _dossier(
        "शिव-पार्वती विवाह",
        "Shiva Purana, Rudra-saṃhitā, Pārvatī-khaṇḍa, chapters 37–47",
        [_ref("Shiva Purana, Pārvatī-khaṇḍa 37–47", SHIVA,
              "The section covers the betrothal arrangements, arrival of the gods, Shiva's wedding procession and the marriage celebrations. Use the chapter sequence and source-specific details.")],
        ["The wedding follows Parvati's penance and Shiva's consent in this recension.",
         "Distinguish the marriage procession from the ceremony itself."],
        ["Importing details from a different text without labeling the variant."]
    ),
    "mahishasura": _dossier(
        "माँ दुर्गा और महिषासुर",
        "Markandeya Purana, Devī-Māhātmya, chapters 81–84",
        [
            _ref("Markandeya Purana 81–82", "https://www.wisdomlib.org/hinduism/book/the-markandeya-purana/d/doc117157.html",
                 "The gods are defeated by the Asuras; their energies combine in the Goddess; the gods offer her weapons and she fights the Asura forces."),
            _ref("Markandeya Purana 83–84", "https://www.wisdomlib.org/hinduism/book/the-markandeya-purana/d/doc117158.html",
                 "The battle continues and the Goddess finally slays Mahishasura.")
        ],
        ["The Goddess is formed from the combined energies of the gods in this account.",
         "The battle and slaying of Mahishasura are the central events."],
        ["Treating all later iconographic details as explicit events in these chapters."]
    ),
    "chanda_munda": _dossier(
        "चंड-मुंड का वध",
        "Markandeya Purana, Devī-Māhātmya, chapter 87",
        [_ref("Markandeya Purana 87",
              "https://www.wisdomlib.org/hinduism/book/the-markandeya-purana/d/doc117166.html",
              "Kali destroys the Asura army and the generals Chanda and Munda; Chandika gives her the name Chamunda.")],
        ["Kali/Chamunda's role must be distinguished from Chandika's.",
         "The name Chamunda is connected to Chanda and Munda in this narrative."],
        ["Confusing Chanda-Munda with Shumbha-Nishumbha or Raktabija."]
    ),
    "raktabija": _dossier(
        "रक्तबीज का वध",
        "Markandeya Purana, Devī-Māhātmya, chapter 88",
        [_ref("Markandeya Purana 88",
              "https://www.wisdomlib.org/hinduism/book/the-markandeya-purana/d/doc117167.html",
              "Raktabija's blood gives rise to further Asuras when it falls; the Goddess and her fierce power prevent the blood from spreading and defeat him.")],
        ["Raktabija's multiplication through spilled blood is the defining challenge.",
         "The Goddess's strategy must follow the chapter's account."],
        ["Changing the mechanism into ordinary cloning or unrelated magic."]
    ),
    "shumbha_nishumbha": _dossier(
        "शुंभ-निशुंभ का वध",
        "Markandeya Purana, Devī-Māhātmya, chapters 85–92",
        [
            _ref("Markandeya Purana 85–87", "https://www.wisdomlib.org/hinduism/book/the-markandeya-purana/d/doc117163.html",
                 "Shumbha and Nishumbha conquer the gods; the Goddess is invoked; the messenger and ensuing battles are narrated."),
            _ref("Markandeya Purana 88–92", "https://www.wisdomlib.org/hinduism/book/the-markandeya-purana/d/doc117173.html",
                 "The narrative includes Raktabija, the defeat of Nishumbha and Shumbha, and the concluding eulogy.")
        ],
        ["Keep the order of the battles and named Asura commanders clear.",
         "The Goddess's many forms are part of this textual narrative."],
        ["Collapsing all battles into one fight or attributing every feat to one form without source support."]
    ),
    "lakshmi_ganga_saraswati": _dossier(
        "लक्ष्मी, गंगा और सरस्वती की कथा",
        "Devi Bhagavata Purana, Book 9, chapters 6–7",
        [
            _ref("Devi Bhagavata Purana 9.6",
                 "https://www.wisdomlib.org/hinduism/book/devi-bhagavata-purana/d/doc57319.html",
                 "The chapter narrates the earthly manifestations of Lakshmi, Ganga and Saraswati and their relationship with Narayana."),
            _ref("Devi Bhagavata Purana 9.7",
                 "https://www.wisdomlib.org/hinduism/book/devi-bhagavata-purana/d/doc57320.html",
                 "The chapter narrates the curses involving Ganga, Saraswati and Lakshmi.")
        ],
        ["Attribute this specific account to Devi Bhagavata Purana.",
         "Do not treat the river manifestations as the entirety of the goddesses' identities."],
        ["Blending this account with a different Purana's origin story without labeling it."]
    ),
    "satyavrata": _dossier(
        "सत्यव्रत और माँ सरस्वती की कृपा",
        "Devi Bhagavata Purana, Third Skandha, chapter 9, verses 45–48",
        [_ref("Devi Bhagavata Purana 3.9.45–48",
              "https://www.wisdomlib.org/hinduism/book/devi-bhagavata-purana/d/doc57142.html",
              "The text gives the example of an unlearned Brahmin named Satyavrata whose utterance of the Saraswati seed-syllable is followed by the Goddess's grace and poetic ability.")],
        ["The character is Satyavrata.",
         "The source presents a devotional account of the power of Saraswati's seed-syllable."],
        ["Claiming that this is a modern historical biography or a scientifically verified event.",
         "Writing the seed syllable incorrectly as a scriptural quotation."]
    ),
    "lakshmi_birth": _dossier(
        "महालक्ष्मी का प्राकट्य",
        "Devi Bhagavata Purana, Book 9, chapter 16",
        [_ref("Devi Bhagavata Purana 9.16", DEVI_BHAGAVATA,
              "The chapter is titled the incarnation of Mahalakshmi in the house of Kushadhvaja. Use only the events stated in this chapter; do not merge with the ocean-churning account.")],
        ["This is the Devi Bhagavata's specific account of Mahalakshmi's manifestation."],
        ["Claiming this is identical to every account of Lakshmi emerging from the ocean."]
    ),
    "kartikeya_birth": _dossier(
        "कार्तिकेय का जन्म",
        "Valmiki Ramayana, Bāla-kāṇḍa, sargas 1.36–1.37; Shiva Purana, Kumāra-khaṇḍa, chapter 2",
        [
            _ref("Valmiki Ramayana, Bāla-kāṇḍa 1.36–1.37",
                 "https://heritage.iitk.ac.in/VRAM/section/754",
                 "Vishvamitra narrates the birth of Karttikeya in the context of the gods' need for a commander."),
            _ref("Shiva Purana, Rudra-saṃhitā, Kumāra-khaṇḍa 2", SHIVA,
                 "The Shiva Purana contains its own account of the birth of Shiva's son; keep its version distinct from the Ramayana telling.")
        ],
        ["Name the source version used.",
         "The birth narrative is connected to the gods' need for a commander against Taraka in these tellings."],
        ["Combining incompatible birth sequences as if they are one source."]
    ),
    "tarakasura": _dossier(
        "कार्तिकेय और तारकासुर",
        "Shiva Purana, Rudra-saṃhitā, Kumāra-khaṇḍa, chapters 5–10; Skanda Purana, chapter 70",
        [
            _ref("Shiva Purana, Kumāra-khaṇḍa 5–10", SHIVA,
                 "Kartikeya is crowned and leads the divine forces; the battles culminate in Taraka's defeat."),
            _ref("Skanda Purana, chapter 70",
                 "https://www.wisdomlib.org/hinduism/book/the-skanda-purana/d/doc493434.html",
                 "This chapter is titled the birth of Karttikeya and describes his birth and the exploit of slaying Taraka.")
        ],
        ["Kartikeya is the commander who defeats Taraka in this account.",
         "Keep the sequence of birth, coronation and battle coherent."],
        ["Attributing Taraka's defeat to Ganesha or another deity."]
    ),
    "vamana_bali": _dossier(
        "वामन अवतार और राजा बलि",
        "Bhagavata Purana, Eighth Skandha, chapters 8.17–8.23",
        [_ref("Bhagavata Purana 8.17–8.23",
              BHAGAVATA,
              "Vishnu manifests as Vamana, visits Bali's sacrifice, asks for three paces of land, reveals the cosmic form, binds Bali and later grants him a place in Sutala.")],
        ["The three paces of land are central.",
         "Bali's response and subsequent placement in Sutala belong to this account."],
        ["Claiming Bali is simply killed by Vamana.",
         "Changing the three paces into three ordinary steps on a map."]
    ),
    "matsya": _dossier(
        "मत्स्य अवतार और प्रलय से रक्षा",
        "Bhagavata Purana, Eighth Skandha, chapter 8.24",
        [_ref("Bhagavata Purana 8.24", BHAGAVATA,
              "The chapter narrates Vishnu's fish incarnation and the protection/instruction associated with the coming deluge. Use only the version's named figures and events.")],
        ["Identify the story as the Bhagavata's Matsya account.",
         "Do not merge details from other Matsya Purana recensions without labeling."],
        ["Presenting a composite of different flood traditions as one exact text."]
    ),
    "varaha": _dossier(
        "वराह अवतार और पृथ्वी का उद्धार",
        "Bhagavata Purana, Third Skandha, chapters 3.13 and 3.17–3.19",
        [_ref("Bhagavata Purana 3.13, 3.17–3.19", BHAGAVATA,
              "The text narrates the appearance of Varaha, the conflict with Hiranyaksha and the recovery of the Earth from the cosmic waters.")],
        ["Varaha is Vishnu's boar incarnation in this account.",
         "Hiranyaksha is the antagonist in the cited battle."],
        ["Adding details from other Varaha recensions without attribution."]
    ),
    "prahlada": _dossier(
        "भक्त प्रह्लाद और नृसिंह भगवान",
        "Bhagavata Purana, Seventh Skandha, chapters 7.4–7.9",
        [_ref("Bhagavata Purana 7.4–7.9", BHAGAVATA,
              "The chapters describe Prahlada's devotion, Hiranyakashipu's attempts to suppress him, the manifestation of Narasimha, the slaying of Hiranyakashipu and Prahlada's praise.")],
        ["Prahlada remains devoted to Vishnu.",
         "Narasimha's manifestation and Hiranyakashipu's death follow the source's account."],
        ["Claiming Prahlada personally kills Hiranyakashipu.",
         "Changing the form or circumstances of Narasimha's appearance."]
    ),
    "gajendra": _dossier(
        "गजेंद्र मोक्ष",
        "Bhagavata Purana, Eighth Skandha, chapters 8.2–8.4",
        [_ref("Bhagavata Purana 8.2–8.4", BHAGAVATA,
              "An elephant king is seized by a crocodile; after prolonged struggle he calls upon the Supreme Lord; Vishnu responds and grants liberation.")],
        ["The elephant is named Gajendra in the tradition.",
         "The rescue follows Gajendra's surrender and prayer."],
        ["Making the episode a hunting story or claiming Gajendra defeats the crocodile unaided."]
    ),
    "dhruva": _dossier(
        "बालक ध्रुव की अटूट भक्ति",
        "Bhagavata Purana, Fourth Skandha, chapters 4.8–4.12",
        [
            _ref("Bhagavata Purana 4.8",
                 "https://www.wisdomlib.org/hinduism/book/the-bhagavata-purana/d/doc1127092.html",
                 "Dhruva is hurt by his stepmother's words; his mother directs him toward Vishnu; Narada guides him toward penance."),
            _ref("Bhagavata Purana 4.9–4.12", BHAGAVATA,
                 "The remaining chapters narrate Dhruva's austerities, Vishnu's appearance, the boon and Dhruva's celestial station.")
        ],
        ["Dhruva is the son of Uttanapada and Suniti.",
         "Narada guides Dhruva's worship.",
         "This Bhagavata version should not be blended with the Vishnu Purana's variant details."],
        ["Claiming Dhruva is a grown warrior when he begins his penance.",
         "Importing the Vishnu Purana's differing details into this Bhagavata version."]
    ),
    "ambarisha": _dossier(
        "राजा अंबरीष और दुर्वासा ऋषि",
        "Bhagavata Purana, Ninth Skandha, chapters 9.4–9.5",
        [
            _ref("Bhagavata Purana 9.4", BHAGAVATA,
                 "The chapter introduces King Ambarisha's devotion and the observance of his vow."),
            _ref("Bhagavata Purana 9.5",
                 "https://www.wisdomlib.org/hinduism/book/the-bhagavata-purana/d/doc1128844.html",
                 "The story concludes with Durvasa's anger, the Sudarshana episode and the Lord's protection of the devotee.")
        ],
        ["Ambarisha is portrayed as a devoted king.",
         "Durvasa's anger and the Sudarshana episode are part of this account."],
        ["Claiming Ambarisha attacks or defeats Durvasa in battle."]
    ),
    "aditya_hridayam": _dossier(
        "श्रीराम और आदित्य हृदय स्तोत्र",
        "Valmiki Ramayana, Yuddha-kāṇḍa, sarga 6.105",
        [
            _ref("Valmiki Ramayana, Yuddha-kāṇḍa 6.105",
                 "https://sanskritdocuments.org/sites/valmikiramayan/yuddha/sarga105/yuddharoman105.htm",
                 "Agastya approaches the battle-weary Rama and teaches him the Aditya Hridaya hymn in praise of Surya before the encounter with Ravana.")
        ],
        ["Agastya teaches the hymn to Rama in the battlefield context.",
         "The hymn praises Surya; it is not a weapon or a physical intervention."],
        ["Claiming Surya personally fights Ravana in this sarga."]
    ),
    "karna_birth": _dossier(
        "कर्ण का जन्म और सूर्यदेव का वरदान",
        "Mahabharata, Ādi Parva, chapter 1.104 (Karna-Janma episode)",
        [_ref("Mahabharata, Ādi Parva 1.104",
              "https://vedapath.app/en/mahabharata-bori/adi-parva/104",
              "Kunti invokes Surya using the mantra received from Durvasa; Karna is born with natural armour and earrings. The cited BORI Critical Edition chapter is the chosen reference.")],
        ["Kunti invokes Surya before her marriage.",
         "Karna is born with natural armour and earrings in this account."],
        ["Claiming Kunti was already married to Pandu at Karna's birth.",
         "Claiming Karna's armour was given to him later by a human smith."]
    ),
    "akshaya_patra": _dossier(
        "सूर्यदेव और अक्षय पात्र",
        "Mahabharata, Vana Parva, chapter 3 (Yudhishthira and Surya)",
        [_ref("Mahabharata, Vana Parva 3.1–3 (chapter 3)",
              "https://sacred-texts.com/book/the-mahabharata-book-3-vana-parva/section-iii",
              "During the Pandavas' forest exile, Yudhishthira prays to Surya for food; Surya grants the Akshaya Patra, which provides food under the conditions stated in the epic.")],
        ["Yudhishthira receives the vessel during the forest exile.",
         "The vessel provides inexhaustible food while Draupadi has not yet eaten; after she eats, the day's food is exhausted.",
         "The vessel's conditions must not be omitted or changed."],
        ["Claiming the vessel produces food without limit after Draupadi has eaten, contrary to the episode's condition."]
    ),
    "hanuman_leap": _dossier(
        "हनुमान जी की समुद्र लांघने की छलांग",
        "Valmiki Ramayana, Sundara-kāṇḍa, sarga 5.1",
        [_ref("Valmiki Ramayana, Sundara-kāṇḍa 5.1",
              "https://sanskritdocuments.org/sites/valmikiramayan/sundara/sarga1/sundararoman1.htm",
              "Hanuman gathers his strength, prepares at Mahendra mountain and leaps across the ocean toward Lanka.")],
        ["The leap begins from Mahendra mountain in this sarga.",
         "Hanuman's strength and resolve are central."],
        ["Giving Hanuman wings as a generic physical trait.",
         "Having Hanuman fly from Ayodhya or Kailasa."]
    ),
    "hanuman_sita": _dossier(
        "हनुमान जी और माता सीता की भेंट",
        "Valmiki Ramayana, Sundara-kāṇḍa, sargas 5.13–5.35",
        [_ref("Valmiki Ramayana, Sundara-kāṇḍa 5.13–5.35",
              "https://sanskritdocuments.org/sites/valmikiramayan/sundara/sarga35/sundararoman35.htm",
              "Hanuman and Sita speak in the Ashoka grove; Sita asks Hanuman to establish his identity and recount Rama and Lakshmana's characteristics.")],
        ["Sita is in the Ashoka grove in Lanka.",
         "Hanuman establishes his identity as Rama's messenger."],
        ["Claiming Hanuman meets Sita in Ayodhya or Dvaraka."]
    ),
    "hanuman_lanka": _dossier(
        "हनुमान जी द्वारा लंका दहन",
        "Valmiki Ramayana, Sundara-kāṇḍa, sarga 5.54",
        [
            _ref("Valmiki Ramayana, Sundara-kāṇḍa 5.54",
                 "https://sanskritdocuments.org/sites/valmikiramayan/sundara/sarga54/sundararoman54.htm",
                 "With his tail already burning, Hanuman moves across Lanka's houses and sets the city ablaze; Vibhishana's residence is spared.")
        ],
        ["Hanuman's tail is already burning at the start of this sarga.",
         "Vibhishana's residence is spared in this account."],
        ["Claiming Hanuman burns Lanka before meeting Sita."]
    ),
    "rama_birth": _dossier(
        "श्रीराम का जन्म",
        "Valmiki Ramayana, Bāla-kāṇḍa, sargas 1.12–1.18 (especially 1.18)",
        [_ref("Valmiki Ramayana, Bāla-kāṇḍa 1.12–1.18",
              RAMAYANA_INDEX,
              "Dasharatha's sacrifice and the divine distribution of the offering precede the birth of Rama and his brothers to the queens.")],
        ["The sacrifice and the birth are sequential events.",
         "Rama, Bharata, Lakshmana and Shatrughna are born in Dasharatha's family."],
        ["Inventing an ordinary human conception narrative that contradicts the cited account."]
    ),
    "ahilya": _dossier(
        "अहिल्या उद्धार",
        "Valmiki Ramayana, Bāla-kāṇḍa, sargas 1.48–1.49",
        [_ref("Valmiki Ramayana, Bāla-kāṇḍa 1.48–1.49", RAMAYANA_INDEX,
              "Vishvamitra recounts Gautama's curse; Rama arrives at the hermitage and Ahalya is released from the curse in the Ramayana's telling.")],
        ["Gautama's curse and Ahalya's release are the narrative frame.",
         "Follow the Valmiki text's wording rather than later popular embellishments."],
        ["Claiming Ahalya was turned into a stone in the cited Valmiki passage without qualification."]
    ),
    "sita_swayamvara": _dossier(
        "सीता स्वयंवर और शिवधनुष",
        "Valmiki Ramayana, Bāla-kāṇḍa, sargas 1.66–1.73",
        [_ref("Valmiki Ramayana, Bāla-kāṇḍa 1.66–1.73", RAMAYANA_INDEX,
              "Janaka describes the bow and the condition; Rama strings and breaks it; the message is sent to Dasharatha and the marriage arrangements follow.")],
        ["Janaka sets the bow as the condition.",
         "Rama strings and breaks the bow before the marriage arrangements."],
        ["Claiming Rama wins by defeating every king in a duel."]
    ),
    "ganga_descent": _dossier(
        "भगीरथ और गंगा का पृथ्वी पर अवतरण",
        "Valmiki Ramayana, Bāla-kāṇḍa, sargas 1.38–1.44",
        [
            _ref("Valmiki Ramayana, Bāla-kāṇḍa 1.42",
                 "https://www.sanskritdocuments.org/sites/valmikiramayan/baala/sarga42/balaitrans42.htm",
                 "Bhagiratha's penance leads to Brahma's agreement to the descent; Shiva is designated to bear the force of Ganga."),
            _ref("Valmiki Ramayana, Bāla-kāṇḍa 1.43–1.44", RAMAYANA_INDEX,
                 "Shiva bears Ganga's descent; the river follows Bhagiratha and the ancestors are redeemed.")
        ],
        ["Bhagiratha's penance is essential.",
         "Shiva bears the force of Ganga before she reaches the earth."],
        ["Claiming Ganga falls directly to earth without Shiva in this Valmiki account."]
    ),
    "nala_damayanti": _dossier(
        "नल-दमयंती की कथा",
        "Mahabharata, Vana Parva, Nalopakhyana, sections LIII–LXXIX (K. M. Ganguli translation)",
        [_ref("Mahabharata, Vana Parva, sections LIII–LXXIX",
              "https://sacred-texts.com/hin/m03/m03053.htm",
              "The narrative follows Nala and Damayanti's meeting through the swan, their marriage, Nala's loss at dice, separation, trials and eventual reunion.")],
        ["Keep the sequence of the swan's message, marriage, dice loss, separation and reunion.",
         "This is the Nalopakhyana as embedded in the Mahabharata."],
        ["Inventing a different cause for Nala's exile or changing the spouses."]
    ),
    "savitri_satyavan": _dossier(
        "सावित्री और सत्यवान",
        "Mahabharata, Vana Parva, Pativrata-mahatmya, beginning at section CCLXLI (K. M. Ganguli translation)",
        [
            _ref("Mahabharata, Vana Parva, Pativrata-mahatmya, sections CCLXLI–CCXLII",
                 "https://www.bharatadesam.org/Mahabharata/m03/m03291.htm",
                 "Markandeya introduces Savitri; the narrative explains her choice of Satyavan and Narada's warning about his short life."),
            _ref("Mahabharata, Vana Parva, Pativrata-mahatmya, sections CCXLIII–CCXLV",
                 "https://www.bharatadesam.org/Mahabharata/m03/m03295.htm",
                 "Savitri keeps her vow, follows Yama after Satyavan's death, obtains boons and secures Satyavan's return to life.")
        ],
        ["Attribute this episode to the Mahabharata's Pativrata-mahatmya.",
         "Do not turn the story into an account of Savitri defeating Yama in physical combat."],
        ["Inventing a different husband or source tradition."]
    ),
    "gita_arjuna": _dossier(
        "अर्जुन का विषाद और श्रीकृष्ण का उपदेश",
        "Bhagavad Gita, chapters 1.28–1.47 and 2.1–2.11",
        [_ref("Bhagavad Gita 1.28–1.47; 2.1–2.11",
              "https://www.wisdomlib.org/hinduism/book/shrimad-bhagavad-gita",
              "On the battlefield Arjuna is overwhelmed by grief and moral conflict; he sets aside his bow and turns to Krishna for guidance. The teaching begins in chapter 2.")],
        ["The setting is Kurukshetra before the battle begins.",
         "Arjuna's crisis is moral and emotional, not cowardice alone."],
        ["Claiming Krishna physically fights in Arjuna's place in this dialogue."]
    ),
    "gita_vishvarupa": _dossier(
        "श्रीकृष्ण का विराट स्वरूप",
        "Bhagavad Gita, chapter 11, verses 1–55",
        [_ref("Bhagavad Gita 11.1–11.55",
              "https://dhih.org/bhagavad-gita/chapter-11/",
              "Arjuna asks to see Krishna's divine form; Krishna grants divine sight; Arjuna beholds the universal form, is overwhelmed and offers praise.")],
        ["Arjuna asks to see the divine form.",
         "Divine sight is granted before the vision.",
         "Arjuna responds with awe and fear."],
        ["Treating the vision as a physical battle scene or a separate avatar."]
    ),
    "gita_karma": _dossier(
        "भगवद्गीता का कर्मयोग",
        "Bhagavad Gita, chapter 3, verses 1–43",
        [_ref("Bhagavad Gita 3.1–3.43",
              "https://www.wisdomlib.org/hinduism/book/shrimad-bhagavad-gita",
              "Krishna explains disciplined action, duty, sacrifice and action without attachment; the chapter is a teaching dialogue, not a separate mythic adventure.")],
        ["Label the result as a teaching-based retelling of Krishna's discourse.",
         "Do not invent a new event to dramatize the doctrine."],
        ["Claiming chapter 3 narrates a separate battle or miracle."]
    ),
    "garuda_boon": _dossier(
        "गरुड़ की भक्ति और विष्णु का वरदान",
        "Garuda Purana, abridged narrative section 'Lord Vishnu Blesses Garuda' (Wisdomlib abridged edition)",
        [_ref("Garuda Purana, abridged section 'Lord Vishnu Blesses Garuda'",
              "https://www.wisdomlib.org/hinduism/book/the-garuda-purana/d/doc59294.html",
              "The abridged text recounts Garuda's austerities, his wish to free Vinata, his request to become Vishnu's vehicle and Vishnu's granting of the boons. This is an abridged retelling; do not assign an unverified chapter or verse number.")],
        ["Explicitly identify the source as an abridged Garuda Purana section.",
         "Do not invent a chapter or verse number."],
        ["Claiming this section is a critical-edition Sanskrit passage with verified verse numbering."]
    ),
    "saraswati_yajnavalkya": _dossier(
        "याज्ञवल्क्य और माँ सरस्वती की स्तुति",
        "Devi Bhagavata Purana, Book 9, chapter 5",
        [_ref("Devi Bhagavata Purana 9.5", DEVI_BHAGAVATA,
              "The chapter is a Saraswati stotra by Yajnavalkya. Treat it as a devotional discourse retelling; do not invent a separate miraculous plot beyond the chapter.")],
        ["Identify the episode as Yajnavalkya's hymn to Saraswati.",
         "Keep the retelling focused on prayer, knowledge and the hymn."],
        ["Inventing a battle, curse or boon not stated in the chapter."]
    ),
    "samudra_lakshmi": _dossier(
        "समुद्र मंथन से माता लक्ष्मी का प्राकट्य",
        "Bhagavata Purana, Eighth Skandha, chapters 8.6–8.8; Devi Bhagavata Purana, Book 9, chapter 41",
        [
            _ref("Bhagavata Purana 8.6–8.8", BHAGAVATA,
                 "The ocean is churned; after the poison episode, Lakshmi manifests among the treasures and chooses Vishnu."),
            _ref("Devi Bhagavata Purana 9.41", DEVI_BHAGAVATA,
                 "A separate Shakta telling of the churning of the ocean and the appearance of Lakshmi.")
        ],
        ["Keep the selected Purana's sequence and details consistent.",
         "Lakshmi's appearance is a distinct event within the larger churning narrative."],
        ["Claiming all texts give identical lists or order of treasures."]
    ),
    "samudra_mohini": _dossier(
        "मोहिनी अवतार और अमृत का वितरण",
        "Bhagavata Purana, Eighth Skandha, chapters 8.8–8.12",
        [_ref("Bhagavata Purana 8.8–8.12", BHAGAVATA,
              "After the churning and emergence of nectar, Vishnu manifests as Mohini; the nectar is distributed, and the conflict between Devas and Asuras continues.")],
        ["Mohini is Vishnu's form in this Bhagavata account.",
         "Keep the distribution of nectar and the ensuing conflict in source order."],
        ["Portraying Mohini as a separate goddess unrelated to Vishnu in this source account."]
    ),
    "vishnu_purana_dhruva": _dossier(
        "विष्णु पुराण में ध्रुव की तपस्या",
        "Vishnu Purana, Book 1, chapters 11–12",
        [
            _ref("Vishnu Purana 1.11",
                 "https://nithinpalal.com/granthalaya/purana/vishnu/1-11",
                 "Dhruva is rejected by his stepmother, turns to his mother Suniti, leaves home and meets the seven sages."),
            _ref("Vishnu Purana 1.12",
                 "https://nithinpalal.com/granthalaya/purana/vishnu/1-12",
                 "The chapter narrates Dhruva's penance, Vishnu's appearance and the granting of the pole-star position. This version differs in details from Bhagavata Purana 4.8–4.12.")
        ],
        ["Identify this specifically as the Vishnu Purana version.",
         "Do not import Narada's guidance or other Bhagavata-specific details without noting a variant."],
        ["Blending the Bhagavata and Vishnu Purana versions without attribution."],
        source_note="The cited site provides a modern verse-by-verse English rendering whose glosses are the site author's own meaning; use the Sanskrit verse/chapter anchors and do not present the English wording as a critical scholarly translation."
    ),
    "vishnu_purana_prahlada": _dossier(
        "विष्णु पुराण में प्रह्लाद की भक्ति",
        "Vishnu Purana, Book 1, chapter 1.18",
        [
            _ref("Vishnu Purana 1.18",
                 "https://nithinpalal.com/granthalaya/purana/vishnu/1-18",
                 "Prahlada remains devoted to Vishnu despite his father's hostility; attempts to poison and kill him fail, and he prays for the priests who are endangered.")
        ],
        ["Attribute this account to the Vishnu Purana.",
         "Prahlada's devotion and his father's hostility are central."],
        ["Importing Bhagavata-only dialogue or scene details as if present in this recension."],
        source_note="The cited site provides a modern verse-by-verse English rendering whose glosses are the site author's own meaning; use the Sanskrit verse/chapter anchors and do not present the English wording as a critical scholarly translation."
    ),
    "vishnu_purana_manthan": _dossier(
        "विष्णु पुराण में समुद्र मंथन",
        "Vishnu Purana, Book 1, chapter 1.9",
        [_ref("Vishnu Purana 1.9", "https://nithinpalal.com/granthalaya/purana/vishnu/1-9",
              "The chapter narrates Durvasa's curse following Indra's disrespect of the garland, the loss of prosperity, and the Devas and Asuras churning the ocean to recover it.")],
        ["Durvasa's garland and Indra's disrespect precede the loss of prosperity.",
         "The churning is undertaken to recover prosperity."],
        ["Claiming the chapter begins with the poison or with Lakshmi's emergence."],
        source_note="The cited site provides a modern verse-by-verse English rendering whose glosses are the site author's own meaning; use the Sanskrit verse/chapter anchors and do not present the English wording as a critical scholarly translation."
    ),
    "narasimha_manifestation": _dossier(
        "भगवान नृसिंह का प्राकट्य",
        "Bhagavata Purana, Seventh Skandha, chapters 7.8–7.9",
        [_ref("Bhagavata Purana 7.8–7.9", BHAGAVATA,
              "Narasimha manifests from the pillar in response to Hiranyakashipu's challenge, slays him in the threshold setting described by the text, and is praised by Prahlada.")],
        ["Narasimha's form is neither simply human nor simply lion.",
         "The time, place and circumstances of the slaying must follow the chapter."],
        ["Changing the threshold, time or manner of the event into an unrelated battle."]
    ),


    "garuda_queries": _dossier(
        "गरुड़ के प्रश्न और भगवान विष्णु का उत्तर",
        "Garuda Purana, abridged section 'Garuda Queries'",
        [_ref("Garuda Purana, abridged section 'Garuda Queries'",
              "https://www.wisdomlib.org/hinduism/book/the-garuda-purana/d/doc59343.html",
              "Garuda visits the three worlds, returns to Vaikuntha and asks Lord Krishna about death, funeral rites and what follows death. The sages' frame narrative recounts Garuda's questions. Treat the source as an abridged translation and keep the story in question-and-answer form.")],
        ["Garuda asks the questions after returning from his visit to the three worlds.",
         "The source is an abridged Garuda Purana dialogue.",
         "Present teachings as the text's religious account, not scientific proof."],
        ["Inventing a battle or physical adventure in this dialogue.",
         "Claiming independent empirical verification of the afterlife descriptions."]
    ),


    "hanuman_sanjeevani": _dossier(
        "हनुमान जी और संजीवनी औषधियाँ",
        "Valmiki Ramayana, Yuddha-kāṇḍa, sarga 6.101",
        [
            _ref("Valmiki Ramayana, Yuddha-kāṇḍa 6.101, verses 1–57",
                 "https://sanskritdocuments.org/sites/valmikiramayan/yuddha/sarga101/yuddharoman101.htm",
                 "Ravana strikes Lakshmana with a śakti weapon; Rama calls Sushena, the physician. Sushena confirms Lakshmana is alive and sends Hanuman to Mount Mahodaya, whose southern peak bears four herbs: Viśalyakaraṇī, Sāvarṇyakaraṇī, Sañjīvakaraṇī and Sandhānī. Hanuman cannot identify them and brings the mountain peak. Sushena extracts and administers the herb through Lakshmana's nose; Lakshmana revives."),
            _ref("Valmiki Ramayana, Yuddha-kāṇḍa 6.101, Sanskrit text",
                 "https://sanskritdocuments.org/sites/valmikiramayan/yuddha/sarga101/yuddhasans101.htm",
                 "The Sanskrit passage gives the four herb names, Hanuman's decision to carry the mountain peak and Sushena's nasal administration.")
        ],
        [
            "Sushena, not Rama, gives Hanuman the medical instruction in this sarga.",
            "The source names four herbs, not one generic plant; 'Sanjeevani' is a popular shorthand, not the complete list in this passage.",
            "The mountain is Mount Mahodaya in this Valmiki passage; Hanuman brings its peak because he cannot identify the herbs.",
            "Sushena administers the crushed herb through Lakshmana's nose; do not say he rubs it onto the skin.",
            "Lakshmana was struck by Ravana's śakti weapon in this episode."
        ],
        [
            "Hanuman has wings or flies like a bird.",
            "Hanuman brings the entire mountain range rather than the mountain peak described in the passage.",
            "Rama directly sends Hanuman for the herb, bypassing Sushena's instruction.",
            "A single named Sanjeevani plant is explicitly identified in this sarga.",
            "The herb is rubbed onto Lakshmana's body or swallowed as a drink."
        ],
        aliases=["संजीवनी", "संजीवनी बूटी", "हनुमान संजीवनी", "hanuman sanjeevani", "sanjeevani herbs"],
        source_note="The familiar 'Sanjeevani Booti' label compresses a more specific Valmiki passage naming four medicinal herbs. This dossier follows Yuddha-kāṇḍa 6.101; later retellings may name the mountain Dronagiri or simplify the herb list. Do not silently merge those variants."
    ),

}

CATEGORY_EPISODES = {
    "ganesha": ["ganesha_birth", "ganesha_marriage"],
    "mahadev": ["neelkanth", "daksha_yajna", "tripura"],
    "krishna": ["sudama", "govardhan", "kaliya", "putana", "damodara"],
    "rama": ["rama_birth", "ahilya", "sita_swayamvara", "ganga_descent"],
    "hanuman": ["hanuman_leap", "hanuman_sita", "hanuman_lanka", "hanuman_sanjeevani"],
    "parvati": ["parvati_birth", "parvati_penance", "parvati_marriage"],
    "durga": ["mahishasura", "chanda_munda", "raktabija", "shumbha_nishumbha"],
    "lakshmi": ["samudra_lakshmi", "lakshmi_birth", "lakshmi_ganga_saraswati"],
    "saraswati": ["satyavrata", "saraswati_yajnavalkya", "lakshmi_ganga_saraswati"],
    "kartikeya": ["kartikeya_birth", "tarakasura"],
    "vishnu": ["vamana_bali", "matsya", "varaha", "dhruva"],
    "narasimha": ["prahlada", "narasimha_manifestation"],
    "surya": ["aditya_hridayam", "karna_birth", "akshaya_patra"],
    "krishna_bala": ["putana", "damodara", "kaliya"],
    "shiva_parvati": ["parvati_penance", "parvati_marriage", "daksha_yajna"],
    "ramayana": ["rama_birth", "ahilya", "sita_swayamvara", "ganga_descent", "hanuman_leap", "hanuman_sanjeevani"],
    "mahabharata": ["karna_birth", "nala_damayanti", "savitri_satyavan", "akshaya_patra"],
    "bhagavad_gita": ["gita_arjuna", "gita_vishvarupa", "gita_karma"],
    "shiva_purana": ["ganesha_birth", "ganesha_marriage", "daksha_yajna", "tripura", "parvati_marriage"],
    "vishnu_purana": ["vishnu_purana_manthan", "vishnu_purana_dhruva", "vishnu_purana_prahlada"],
    "bhagavata_purana": ["sudama", "govardhan", "dhruva", "prahlada", "gajendra", "vamana_bali"],
    "garuda_purana": ["garuda_boon", "garuda_queries"],
    "devi_bhagavata": ["satyavrata", "lakshmi_ganga_saraswati", "lakshmi_birth"],
    "samudra_manthan": ["neelkanth", "samudra_lakshmi", "samudra_mohini"],
    "devotees": ["sudama", "dhruva", "prahlada", "gajendra", "ambarisha", "satyavrata"],
}


def category_label(category_id: str) -> str:
    for key, label in CATEGORIES:
        if key == category_id:
            return label
    raise ValueError(f"Unknown mythology category: {category_id!r}")


def episodes_for_category(category_id: str) -> list[str]:
    category_label(category_id)
    ids = CATEGORY_EPISODES.get(category_id, [])
    if not ids:
        raise ValueError(f"SOURCE_LIBRARY_NOT_READY: no reviewed source episodes for {category_id}")
    return [SOURCE_DOSSIERS[episode_id]["title"] for episode_id in ids]


def select_next_episode(category_id: str, history: list[dict]) -> str:
    """Prefer never-used episodes; after coverage, choose the least-used episode."""
    eligible = episodes_for_category(category_id)
    counts = {
        topic: sum(
            1 for item in history
            if item.get("category") == category_id and item.get("topic") == topic
        )
        for topic in eligible
    }
    unused = [topic for topic in eligible if counts[topic] == 0]
    pool = unused or eligible
    return min(pool, key=lambda topic: counts[topic])


def get_source_dossier(topic: str) -> dict:
    normalized = " ".join((topic or "").casefold().split())
    matches = []
    for dossier in SOURCE_DOSSIERS.values():
        for term in dossier["match_terms"]:
            if normalized == " ".join(term.casefold().split()):
                matches.append(dossier)
                break
    if len(matches) != 1:
        raise ValueError(
            "SCRIPTURAL_SOURCE_NOT_CONFIGURED: No unique, curated source dossier "
            "matches this exact episode title. Generation is blocked."
        )
    return matches[0]


def source_library_summary() -> dict:
    return {
        "category_count": len(CATEGORIES),
        "enabled_category_count": sum(bool(CATEGORY_EPISODES.get(key)) for key, _ in CATEGORIES),
        "unique_episode_count": len(SOURCE_DOSSIERS),
        "category_episode_counts": {key: len(CATEGORY_EPISODES.get(key, [])) for key, _ in CATEGORIES},
        "limitation": (
            "AI-assisted source-note validation is not scholarly certification. "
            "Garuda Purana entries explicitly include an abridged translation; "
            "Bhagavad Gita entries are discourse retellings, not separate adventures."
        ),
    }
