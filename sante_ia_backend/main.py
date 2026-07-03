from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import joblib
from deep_translator import GoogleTranslator
from fastapi.middleware.cors import CORSMiddleware


# 1. Initialisation de FastAPI
app = FastAPI(title="Health AI Assistant API (Malagasy)")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Permet à Chrome de parler à l'API
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 2. Chargement du modèle IA et du vectorizer sauvegardés
try:
    model = joblib.load('medical_model.pkl')
    vectorizer = joblib.load('vectorizer.pkl')
    print("✅ Modèle IA et Vectorizer chargés avec succès !")
except Exception as e:
    print(f"❌ Erreur de chargement des fichiers .pkl : {e}")

# 3. Base de connaissances médicales étendue en Malagasy
base_medicale_mg = {
    # --- ARETINA ARA-BIOLOJIKA TOKANA HO AN'NY LEHILAHY ---
    "Prostate Cancer": {
        "anarana": "Homamiadan'ny prostaty",
        "hevitra": "Mila manatona mpitsabo manokana (Urologue). Ilaina ny fitiliana PSA sy ny "
                   "fizahana ny prostaty. Aza tairina fa misy fahasitranana tsara raha hita aloha."
    },
    "Benign Prostatic Hyperplasia": {
        "anarana": "Hyperplasia prostatika benign (BPH) / Prostaty mihalehibe",
        "hevitra": "Miteraka fahasahiranana amin'ny fivoahana ny rany (fofon-drano). Manatona "
                   "dokotera hahazoana fanafody mampalefaka ny hozatra na fandidiana raha ilaina."
    },
    "Prostatitis": {
        "anarana": "Prostatitis (Fivonosan'ny prostaty)",
        "hevitra": "Matetika vokatry ny otrikaretina (bactérie). Mila fitiliana rany sy "
                   "fihinanana fanafody antibiotika araka ny torolalana ara-pitsaboana."
    },
    "Testicular Cancer": {
        "anarana": "Homamiadan'ny testicular",
        "hevitra": "Raha mahatsikaritra vongan-javatra na hangeza eo amin'ny vihy, manatona urologue "
                   "haingana. Azo tsaboina tsara amin'ny alalan'ny fandidiana na chimio."
    },
    "Testicular Torsion": {
        "anarana": "Torsion Testicular (Vihy miolakolaka)",
        "hevitra": "⚠️ FAHASALAMANA MAKA FAHAZAVANA (URGENCE MEDICALE) ! Raha misy fanaintainana mafy "
                   "tampoka eo amin'ny vihy, mandehana any amin'ny hôpitalsy haingana ao anatin'ny "
                   "6 ora mba tsy hahavery ny vihy."
    },
    "Epididymitis": {
        "anarana": "Epididymitis (Fivontosan'ny lalan'ny tsirinaina)",
        "hevitra": "Miteraka fanaintainana sy fivontosana. Mitaky fialan-tsasatra, fampiasana "
                   "fanafody manohitra ny fivontosana, ary antibiotika rehefa avy nanao fitiliana."
    },
    "Hydrocele": {
        "anarana": "Hydrocele / Varicocele / Spermatocele (Rano na lalan-drà mivongana eo amin'ny vihy)",
        "hevitra": "Mila fizahana ultrasound (Échographie) mba hamantarana ny antony. Ny urologue "
                   "no manapa-kevitra raha mila fandidiana madinika na tsia."
    },
    "Erectile Dysfunction": {
        "anarana": "Disfunction erectile (ED) / Olana amin'ny fijoroana",
        "hevitra": "Mety ho vokatry ny rari-tsaina, olana amin'ny lalan-drà, na diabeta. Manatona "
                   "dokotera, fadio ny mihinana fanafody tsy fantatra eny an-tsena."
    },
    "Premature Ejaculation": {
        "anarana": "Ejaculation aloha loatra",
        "hevitra": "Olana matetika mifandray amin'ny rari-tsaina na fahazarana. Azo tsaboina "
                   "amin'ny alalan'ny fampiasan-tena (thérapie comportementale) na fanafody."
    },
    "Male Infertility": {
        "anarana": "Tsy fahafahana miteraka lehilahy",
        "hevitra": "Mila manao fitiliana ny tsirinaina (Spermogramme). Mety mila fanovana "
                   "fomba fiaina na fitsaboana hormonina."
    },
    "Balanitis": {
        "anarana": "Balantis (Fivontosan'ny lohan'ny taovam-pananahana)",
        "hevitra": "Diovy tsara amin'ny rano madio sy savony malefaka. Mety mila menaka "
                   "manohitra ny holatra (antifongique) na antibiotika."
    },
    "Phimosis": {
        "anarana": "Phimosis / Paraphimosis (Hodi-tsonia tery loatra)",
        "hevitra": "Raha tsy mety miala ny hodi-tsonia na mametsika ny rany, mila manatona "
                   "dokotera haingana. Ny didim-poitra (circoncision) no vahaolana maharitra."
    },
    "Peyronie Disease": {
        "anarana": "Aretan'i Peyronie (Taovam-pananahana mibiloka)",
        "hevitra": "Vokatry ny tadin-hozatra anatiny. Raha miteraka fanaintainana mandritra "
                   "ny firaisana, manatona urologue handray fitsaboana mety."
    },

    # --- ARETINA LEHIBE MOMBA NY FAHASALAMANA MANERANTANY ---
    "Hypertension": {
        "anarana": "Tosidra ambony (Hypertension)",
        "hevitra": "Fadio ny mihinana sira loatra. Araho maso matetika ny tosidra ary mihinana "
                   "ny fanafody omen'ny dokotera isan'andro."
    },
    "Heart Attack": {
        "anarana": "Aretan'ny fo ischemic (Aretin'ny fo)",
        "hevitra": "⚠️ MAKA FAHAZAVANA ! Raha misy fanaintainana amin'ny tratra miitatra any amin'ny "
                   "tanana havia, mandehana any amin'ny urgence avy hatrany."
    },
    "Stroke": {
        "anarana": "AVC (Tapaka lalan-drà amin'ny loha)",
        "hevitra": "⚠️ URGENCE ! Raha misy fahalemena tampoka amin'ny ilany iray amin'ny vatana na "
                   "fahasahiranana miteny, mandehana any amin'ny hôpitalsy haingana."
    },
    "Lung Cancer": {
        "anarana": "Homamiadan'ny havokavoka",
        "hevitra": "Mifandray betsaka amin'ny sigara. Mila manao fitiliana (Scanner, Radio). "
                   "Aza misalasala manatona mpitsabo amin'ny kohaka lava misy ra."
    },
    "Liver Cancer": {
        "anarana": "Homamiadan'ny aty / Cirrhosis",
        "hevitra": "Mety ho vokatry ny alikaola na Hepatitis B/C. Ilaina ny fanaraha-maso "
                   "ny sakafo sy ny fihinanana fanafody manokana."
    },
    "COPD": {
        "anarana": "Aretan'ny havokavoka mitaiza (COPD)",
        "hevitra": "Fahasahiranana miaina maharitra. Fadio ny setroka rehetra (sigara, saribao) "
                   "ary mampiasà fanafody inhalateur araka ny torolalana."
    },
    "Diabetes": {
        "anarana": "Diabeta karazany 2",
        "hevitra": "Fehezo ny fihinanana siramamy sy ny sakafo matavy. Manaova fanatanjahantena "
                   "ary araho ny fitiliana ny tahan'ny siramamy ao amin'ny ra."
    },
    "Chronic Kidney Disease": {
        "anarana": "Aretan'ny voa mitaiza",
        "hevitra": "Mila fanaraha-maso akaiky ny tosidra sy ny diabeta mba tsy hahasimba ny voa. "
                   "Sotroina rano madio tsara."
    },
    "Alzheimer": {
        "anarana": "Aretan'i Alzheimer / Dementia (Fahaverezan'ny fitadidiana)",
        "hevitra": "Mila fanohanana sy fiarahana amin'ny fianakaviana. Tsy misy fanafody mahasitrana "
                   "tanteraka fa misy fanafody mampitony ny fivoarany."
    },
    "Depression": {
        "anarana": "Ketraka ara-pitsaboana / Fikorontanan'ny tebiteby ankapobeny",
        "hevitra": "Tsy fahalemena ny hakiviana fa aretina. Miresaha amin'ny namana, fianakaviana, "
                   "na mpitsabo momba ny saina (Psychiatre/Psychologue)."
    },
    "Substance Abuse": {
        "anarana": "Aretan'ny fampiasana alikaola sy zava-mahadomelina",
        "hevitra": "Mila fanampiana amin'ny alalan'ny fanentanana sy fitsaboana fanalana "
                   "fiankinan-doha (Désintoxication). Misy fikambanana afaka manampy."
    },
    "HIV AIDS": {
        "anarana": "VIH/SIDA sy STI (Aretina azo avy amin'ny firaisana)",
        "hevitra": "Misy ny fitsaboana ARV maimaim-poana any amin'ny ivon-toeram-pitsaboana "
                   "izay mampitombo ny andro iainana. Mampiasà fimailo foana."
    }
}


# Modèle de données pour valider le texte envoyé par Flutter
class UserInput(BaseModel):
    text: str

# 4. Route de test (Vérifier si l'API fonctionne)
@app.get("/")
def home():
    return {"status": "Mandeha tsara ny API", "version": "1.0"}

# 5. Route principale pour le diagnostic (/predict)
@app.post("/predict")
def diagnostika_endpoint(user_input: UserInput):
    phrase_mg = user_input.text.strip()
    
    if not phrase_mg:
        raise HTTPException(status_code=400, detail="Tsy misy teny voaray")
        
    try:
        # Traduction Malagasy -> Anglais (NLP)
        phrase_en = GoogleTranslator(source='mg', target='en').translate(phrase_mg)
        
        # Prédiction numérique
        input_vector = vectorizer.transform([phrase_en.lower()])
        prediction_en = model.predict(input_vector)[0].strip()
        
        # Recherche dans la base de données Malagasy
        if prediction_en in base_medicale_mg:
            info = base_medicale_mg[prediction_en]
            return {
                "symptom_received": phrase_mg,
                "translated_nlp": phrase_en,
                "disease": info["anarana"],
                "advice": info["hevitra"]
            }
        else:
            return {
                "symptom_received": phrase_mg,
                "translated_nlp": phrase_en,
                "disease": f"Aretina tsy mbola voasoratra ({prediction_en})",
                "advice": "Manatona dokotera na CSB akaiky indrindra raha misy tsy fahasalamana."
            }
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Nisy olana ara-teknika: {str(e)}")
