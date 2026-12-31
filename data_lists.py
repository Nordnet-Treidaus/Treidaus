NAMES = {
    "NOKIA.HE": "Nokia", "NDA-FI.HE": "Nordea", "KNEBV.HE": "KONE", "SAMPO.HE": "Sampo", "NESTE.HE": "Neste",
    "FORTUM.HE": "Fortum", "WRT1V.HE": "Wärtsilä", "METSO.HE": "Metso", "ORNBV.HE": "Orion", "UPM.HE": "UPM-Kymmene",
    "KESKOB.HE": "Kesko", "STERV.HE": "Stora Enso", "KCR.HE": "Konecranes", "VALMT.HE": "Valmet", "ELISA.HE": "Elisa",
    "HIAB.HE": "Hiab", "MANTA.HE": "Mandatum", "HUH1V.HE": "Huhtamäki", "KEMIRA.HE": "Kemira", "OUT1V.HE": "Outokumpu",
    "TIETO.HE": "TietoEVRY", "LUMO.HE": "Lumo Kodit", "TYRES.HE": "Nokian Renkaat", "BITTI.HE": "Bittium", "QTCOM.HE": "Qt Group",
    "VOLV-B.ST": "Volvo", "ATCO-A.ST": "Atlas Copco", "INVE-B.ST": "Investor", "ERIC-B.ST": "Ericsson", "SEB-A.ST": "SEB",
    "SWED-A.ST": "Swedbank", "SHB-A.ST": "Handelsbanken", "HM-B.ST": "H&M", "ASSA-B.ST": "Assa Abloy", "SAND.ST": "Sandvik",
    "ABB.ST": "ABB", "ALFA.ST": "Alfa Laval", "AZN.ST": "AstraZeneca", "BOL.ST": "Boliden", "ESSITY-B.ST": "Essity",
    "EVO.ST": "Evolution", "HEXA-B.ST": "Hexagon", "NIBE-B.ST": "NIBE", "SAAB-B.ST": "Saab", "SKF-B.ST": "SKF",
    "SAP.DE": "SAP", "SIE.DE": "Siemens", "ALV.DE": "Allianz", "DTE.DE": "Deutsche Telekom", "AIR.DE": "Airbus",
    "RHM.DE": "Rheinmetall", "IFX.DE": "Infineon", "MBG.DE": "Mercedes-Benz", "BMW.DE": "BMW", "BAS.DE": "BASF",
    "MUV2.DE": "Munich Re", "DB1.DE": "Deutsche Börse", "ADS.DE": "Adidas", "BAYN.DE": "Bayer", "VOW3.DE": "Volkswagen",
    "AAPL": "Apple", "MSFT": "Microsoft", "NVDA": "Nvidia", "AMZN": "Amazon", "META": "Meta", "GOOGL": "Alphabet",
    "TSLA": "Tesla", "AVGO": "Broadcom", "COST": "Costco", "NFLX": "Netflix", "AMD": "AMD", "ADBE": "Adobe",
    "PEP": "PepsiCo", "CSCO": "Cisco", "INTC": "Intel", "QCOM": "Qualcomm", "INTU": "Intuit", "AMAT": "Applied Materials",
    "TXN": "Texas Instruments", "ISRG": "Intuitive Surgical", "PLTR": "Palantir", "CRWD": "CrowdStrike",
    "NOVO-B.CO": "Novo Nordisk", "DSV.CO": "DSV", "MAERSK-B.CO": "Maersk", "VWS.CO": "Vestas", "ORSTED.CO": "Ørsted",
    "EQNR.OL": "Equinor", "DNB.OL": "DNB Bank", "KOG.OL": "Kongsberg", "NHY.OL": "Norsk Hydro", "MOWI.OL": "Mowi",
    "^GSPC": "S&P 500", "^NDX": "Nasdaq 100", "^GDAXI": "DAX 40", "^OMXH25": "OMXH25", "^OMX": "OMXS30",
    "GC=F": "Kulta", "SI=F": "Hopea", "BZ=F": "Brent-öljy"
}

MARKETS = {
    "Suomi (OMXH25) [EUR]": ["NOKIA.HE", "NDA-FI.HE", "KNEBV.HE", "SAMPO.HE", "NESTE.HE", "FORTUM.HE", "WRT1V.HE", "METSO.HE", "ORNBV.HE", "UPM.HE", "KESKOB.HE", "STERV.HE", "KCR.HE", "VALMT.HE", "ELISA.HE", "HIAB.HE", "MANTA.HE", "HUH1V.HE", "KEMIRA.HE", "OUT1V.HE", "TIETO.HE", "LUMO.HE", "TYRES.HE", "BITTI.HE", "QTCOM.HE"],
    "Ruotsi (OMXS30) [SEK]": ["VOLV-B.ST", "ATCO-A.ST", "INVE-B.ST", "ERIC-B.ST", "SEB-A.ST", "SWED-A.ST", "SHB-A.ST", "HM-B.ST", "ASSA-B.ST", "SAND.ST", "ABB.ST", "ALFA.ST", "AZN.ST", "BOL.ST", "ESSITY-B.ST", "EVO.ST", "HEXA-B.ST", "NIBE-B.ST", "SAAB-B.ST", "SKF-B.ST"],
    "Saksa (DAX) [EUR]": ["SAP.DE", "SIE.DE", "ALV.DE", "DTE.DE", "AIR.DE", "RHM.DE", "IFX.DE", "MBG.DE", "BMW.DE", "BAS.DE", "MUV2.DE", "DB1.DE", "ADS.DE", "BAYN.DE", "VOW3.DE"],
    "USA (Nasdaq) [USD]": ["AAPL", "MSFT", "NVDA", "AMZN", "META", "GOOGL", "TSLA", "AVGO", "COST", "NFLX", "AMD", "ADBE", "PEP", "CSCO", "INTC", "QCOM", "INTU", "AMAT", "TXN", "ISRG", "PLTR", "CRWD"],
    "Tanska & Norja [DKK/NOK]": ["NOVO-B.CO", "DSV.CO", "MAERSK-B.CO", "VWS.CO", "ORSTED.CO", "EQNR.OL", "DNB.OL", "KOG.OL", "NHY.OL", "MOWI.OL"],
    "Indeksit & Raaka-aineet [USD/EUR]": ["^GSPC", "^NDX", "^GDAXI", "^OMXH25", "^OMX", "GC=F", "SI=F", "BZ=F"]
}
