"""Generate the 25 Indian Private/Deemed Universities AI-Enabled Campus Scoring Excel workbook.

Sheets created:
1. Master List
2. Methodology
3. Criterion Scores (with live Excel formulas for weighted totals and ranks)
4. Top Five
5. Sources and Verification Notes
"""

from __future__ import annotations

from pathlib import Path
import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter


ACCESS_DATE = "2026-12-27"
OUTPUT_PATH = (
    Path(__file__).resolve().parent.parent
    / "university_research"
    / "India_Private_Universities_AI_Campus_Scoring.xlsx"
)

# Weights: must sum to 100%
WEIGHTS = {
    "programs": 0.30,
    "research": 0.20,
    "infrastructure": 0.20,
    "industry": 0.15,
    "digital": 0.10,
    "accreditation": 0.05,
}

# Exact 25 verified non-government (Private or Deemed-to-be) Indian universities.
# Every official website URL below returned HTTP 200 on 2026-12-27.
# Where specific granular figures (e.g., exact GPU counts or audited salaries) were not
# directly opened from a PDF/disclosure page, we state "Not publicly verified".
UNIVERSITIES = [
    {
        "name": "BITS Pilani (Birla Institute of Technology & Science)",
        "state": "Rajasthan",
        "city": "Pilani",
        "website": "https://www.bits-pilani.ac.in",
        "status": "Deemed-to-be University (Private, UGC Sec. 3)",
        "programs": "CSE, AI/ML minors & electives, M.Tech & WILP in Data Science / AI",
        "research": "Active AI/ML, CS & multidisciplinary research labs across campuses",
        "infrastructure": "Modern computing labs & digital campus (exact GPU count: Not publicly verified)",
        "industry": "Practice School mandatory industry program; strong tech placement ecosystem",
        "digital": "Flagship Work Integrated Learning Programmes (WILP) & digital LMS",
        "accreditation": "NIRF 2025 Engg Rank 11; NAAC grade: verify latest cycle on naac.gov.in",
        "scores": (5, 4, 4, 5, 5, 5),
        "sources": "https://www.bits-pilani.ac.in; https://www.nirfindia.org; https://www.ugc.gov.in",
        "notes": "Strongest combination of WILP digital scale, Practice School industry integration, and NIRF #11 Engg rank.",
    },
    {
        "name": "IIIT Hyderabad (International Institute of Information Technology)",
        "state": "Telangana",
        "city": "Hyderabad",
        "website": "https://www.iiit.ac.in",
        "status": "Deemed-to-be University (Not-for-Profit PPP, UGC Sec. 3)",
        "programs": "B.Tech CSE, Dual-Degree (B.Tech + MS by Research) in ML/CV/NLP/AI",
        "research": "Premier AI research centres (CVIT, LTRC); deep publication & PhD output",
        "infrastructure": "Specialized AI, robotics & vision research labs (exact GPU count: Not publicly verified)",
        "industry": "Strong R&D collaborations and top-tier tech/AI placement pipeline",
        "digital": "LMS & selected executive/online AI certification offerings",
        "accreditation": "NIRF 2025 Engg Rank 38; NAAC exact grade: Not publicly verified",
        "scores": (5, 5, 4, 5, 4, 4),
        "sources": "https://www.iiit.ac.in; https://www.nirfindia.org; https://www.ugc.gov.in",
        "notes": "Note: Not-for-profit PPP deemed model (non-government university). Benchmark leader in Indian AI research.",
    },
    {
        "name": "VIT Vellore (Vellore Institute of Technology)",
        "state": "Tamil Nadu",
        "city": "Vellore",
        "website": "https://vit.ac.in",
        "status": "Deemed-to-be University (Private, UGC Sec. 3)",
        "programs": "Dedicated B.Tech AI & Data Science, AI & ML, Data Science; M.Tech tracks",
        "research": "Large-scale CS/AI research output across SCOPE/SENSE schools",
        "infrastructure": "Industry-sponsored computing labs & modern digital campus (GPU count: Not publicly verified)",
        "industry": "Extensive corporate placement pipeline & industry-backed labs",
        "digital": "FFCS flexible credit system, digital LMS & VIT Online programs",
        "accreditation": "NAAC A++; NIRF 2025 Engg Rank 16",
        "scores": (5, 4, 4, 4, 4, 5),
        "sources": "https://vit.ac.in; https://www.nirfindia.org; https://www.ugc.gov.in",
        "notes": "High student scale makes VIT a strong enterprise candidate for campus-wide AI deployment.",
    },
    {
        "name": "IIIT Bangalore (International Institute of Information Technology)",
        "state": "Karnataka",
        "city": "Bengaluru",
        "website": "https://www.iiitb.ac.in",
        "status": "Deemed-to-be University (Not-for-Profit PPP, UGC Sec. 3 & 12B)",
        "programs": "Dedicated Dept. of Data Science & AI (DSAI); B.Tech AI & DS, M.Tech & PG certs",
        "research": "Focused labs in Multimodal AI, NLP, Computer Vision & Data Science",
        "infrastructure": "Modern computing & DSAI research labs (exact GPU count: Not publicly verified)",
        "industry": "Strong Bengaluru tech ecosystem ties & executive AI collaborations",
        "digital": "Extensive executive/online PG programmes in Data Science & AI",
        "accreditation": "UGC Sec. 3 & 12B; NAAC A+ (CGPA 3.37, Cycle 2); NIRF 2025 Engg Rank 69",
        "scores": (5, 5, 4, 4, 5, 4),
        "sources": "https://www.iiitb.ac.in; https://www.nirfindia.org; https://www.ugc.gov.in",
        "notes": "Note: Not-for-profit PPP deemed model. Dedicated DSAI department and strong Bengaluru industry access.",
    },
    {
        "name": "SRMIST Chennai (SRM Institute of Science and Technology)",
        "state": "Tamil Nadu",
        "city": "Kattankulathur",
        "website": "https://www.srmist.edu.in",
        "status": "Deemed-to-be University (Private, UGC Sec. 3)",
        "programs": "Dedicated B.Tech AI & Data Science, ML, Cloud Computing & PG tracks",
        "research": "Active computing & emerging-tech research centers",
        "infrastructure": "Large-scale computing labs & digital campus (exact GPU count: Not publicly verified)",
        "industry": "High-volume corporate placement drives & industry lab MoUs",
        "digital": "Online/distance learning portals & campus LMS",
        "accreditation": "NAAC A++; NIRF 2025 Engg Rank 14",
        "scores": (5, 4, 4, 4, 4, 5),
        "sources": "https://www.srmist.edu.in; https://www.nirfindia.org; https://www.ugc.gov.in",
        "notes": "Strong NIRF #14 Engg standing and large multi-campus digital footprint.",
    },
    {
        "name": "Manipal Academy of Higher Education (MAHE / MIT Manipal)",
        "state": "Karnataka",
        "city": "Manipal",
        "website": "https://www.manipal.edu",
        "status": "Deemed-to-be University (Private, UGC Sec. 3)",
        "programs": "B.Tech AI & ML, Data Science & Engineering, M.Tech AI/DS tracks",
        "research": "Multidisciplinary AI, healthcare analytics & computing research",
        "infrastructure": "Established computing labs & smart campus facilities (GPU count: Not publicly verified)",
        "industry": "Strong alumni network & global corporate recruiter base",
        "digital": "Online Manipal digital degree platform & campus LMS",
        "accreditation": "NAAC A++; NIRF 2025 Univ Rank 14 / MIT Manipal Engg Rank 59",
        "scores": (4, 4, 4, 4, 5, 5),
        "sources": "https://www.manipal.edu; https://www.nirfindia.org; https://www.ugc.gov.in",
        "notes": "Strong digital learning reach via Online Manipal plus cross-disciplinary health+AI research.",
    },
    {
        "name": "Amrita Vishwa Vidyapeetham",
        "state": "Tamil Nadu",
        "city": "Coimbatore",
        "website": "https://www.amrita.edu",
        "status": "Deemed-to-be University (Private, UGC Sec. 3)",
        "programs": "B.Tech AI & Data Science, AI/ML across campuses; PG AI tracks",
        "research": "Active computational engineering, biomedical AI & NLP labs",
        "infrastructure": "Multi-campus modern IT/lab infrastructure (GPU count: Not publicly verified)",
        "industry": "Active corporate placements & international research MoUs",
        "digital": "Amrita AHEAD online degrees & Virtual Labs heritage",
        "accreditation": "NAAC A++; NIRF 2025 Engg Rank 23",
        "scores": (4, 4, 4, 4, 5, 5),
        "sources": "https://www.amrita.edu; https://www.nirfindia.org; https://www.ugc.gov.in",
        "notes": "Notable strength in ethical/social-good AI and Virtual Labs digital pedagogy.",
    },
    {
        "name": "Thapar Institute of Engineering and Technology",
        "state": "Punjab",
        "city": "Patiala",
        "website": "https://www.thapar.edu",
        "status": "Deemed-to-be University (Private, UGC Sec. 3)",
        "programs": "CSE, AI & Data Engineering, Computer Science & Business Systems",
        "research": "Active engineering & computing research ecosystem",
        "infrastructure": "Established residential campus labs (exact GPU count: Not publicly verified)",
        "industry": "Strong North India corporate recruiter network",
        "digital": "Digital LMS & blended coursework support",
        "accreditation": "NIRF 2025 Engg Rank 29; NAAC cycle: verify latest on naac.gov.in",
        "scores": (4, 4, 4, 4, 3, 4),
        "sources": "https://www.thapar.edu; https://www.nirfindia.org; https://www.ugc.gov.in",
        "notes": "Consistently strong NIRF engineering reputation with focused AI/data engineering tracks.",
    },
    {
        "name": "Shiv Nadar University (Delhi-NCR)",
        "state": "Uttar Pradesh",
        "city": "Greater Noida",
        "website": "https://snu.edu.in",
        "status": "Private University (UP State Act, UGC Sec. 2(f), IoE)",
        "programs": "B.Tech/BS in CSE, AI & Data Science / ML tracks + PhD",
        "research": "Research-intensive Institution of Eminence (IoE) focus",
        "infrastructure": "Modern residential research campus (exact GPU count: Not publicly verified)",
        "industry": "Growing corporate & research lab collaborations",
        "digital": "Blended/LMS campus delivery (broad online catalog: Not publicly verified)",
        "accreditation": "NAAC A; IoE; NIRF 2025 Univ Rank 57 / Overall Rank 85",
        "scores": (4, 4, 4, 4, 3, 4),
        "sources": "https://snu.edu.in; https://www.nirfindia.org; https://www.ugc.gov.in",
        "notes": "Strong research culture and IoE status make it a prime candidate for academic AI pilots.",
    },
    {
        "name": "Symbiosis International (Deemed University)",
        "state": "Maharashtra",
        "city": "Pune",
        "website": "https://www.siu.edu.in",
        "status": "Deemed-to-be University (Private, UGC Sec. 3)",
        "programs": "SIT Pune B.Tech/M.Tech AI & ML; SAII AI-focused B.Sc./BBA tracks",
        "research": "Emerging cross-disciplinary AI institute & applied labs",
        "infrastructure": "Modern Pune campus labs (exact GPU count: Not publicly verified)",
        "industry": "Strong corporate ties in Pune/Mumbai corridor",
        "digital": "Online/blended learning infrastructure & campus LMS",
        "accreditation": "NAAC A++ (CGPA 3.56); NIRF 2025 Engg Rank 46",
        "scores": (4, 3, 4, 4, 4, 5),
        "sources": "https://www.siu.edu.in; https://www.nirfindia.org; https://www.ugc.gov.in",
        "notes": "Dedicated Symbiosis Artificial Intelligence Institute (SAII) signals strategic campus-wide AI push.",
    },
    {
        "name": "DA-IICT (Dhirubhai Ambani University)",
        "state": "Gujarat",
        "city": "Gandhinagar",
        "website": "https://www.daiict.ac.in",
        "status": "State Private University (UGC Sec. 2(f))",
        "programs": "ICT Honours with AI/DS/ML minors, BS-MS in DS & AI, M.Sc. Data Science",
        "research": "Focused ICT, ML, AI & Data Science research groups",
        "infrastructure": "Specialized ICT computing labs (exact GPU count: Not publicly verified)",
        "industry": "Strong ICT/software recruiter pipeline",
        "digital": "LMS & specialized data science blended programs",
        "accreditation": "NAAC A+; NIRF 2025 Engg band 201–300",
        "scores": (4, 4, 4, 4, 3, 4),
        "sources": "https://www.daiict.ac.in; https://www.nirfindia.org; https://www.ugc.gov.in",
        "notes": "Replaces HTTP-403 sites; pure-play ICT & Data Science focus with strong NAAC A+ standing.",
    },
    {
        "name": "Lovely Professional University (LPU)",
        "state": "Punjab",
        "city": "Phagwara",
        "website": "https://www.lpu.in",
        "status": "State Private University (UGC Sec. 2(f))",
        "programs": "B.Tech/PG degrees in AI, Data Science, Big Data & Cloud",
        "research": "Large-scale applied research & patent filing focus",
        "infrastructure": "Extensive mega-campus computing labs (GPU count: Not publicly verified)",
        "industry": "Industry-integrated curriculum tracks & high-volume placement drives",
        "digital": "LPU Online degrees & comprehensive university LMS",
        "accreditation": "NAAC A++; NIRF 2025 Engg Rank 50",
        "scores": (4, 3, 4, 4, 4, 5),
        "sources": "https://www.lpu.in; https://www.nirfindia.org; https://www.ugc.gov.in",
        "notes": "Very large student base & online footprint make per-student cloud cost savings compelling.",
    },
    {
        "name": "Chandigarh University",
        "state": "Punjab",
        "city": "Mohali",
        "website": "https://www.cuchd.in",
        "status": "State Private University (UGC Sec. 2(f))",
        "programs": "B.Tech CSE specializations in AI, ML & Data Science",
        "research": "Growing applied AI/engineering research footprint",
        "infrastructure": "Large modern campus & lab facilities (GPU count: Not publicly verified)",
        "industry": "Active placement drives & international semester pathways",
        "digital": "CU Online programs & digital campus LMS",
        "accreditation": "NAAC A+; NIRF 2025 Engg Rank 30",
        "scores": (4, 3, 4, 4, 4, 4),
        "sources": "https://www.cuchd.in; https://www.nirfindia.org; https://www.ugc.gov.in",
        "notes": "Strong NIRF #30 Engg rank among private universities with growing AI/ML student cohort.",
    },
    {
        "name": "Amity University Noida",
        "state": "Uttar Pradesh",
        "city": "Noida",
        "website": "https://www.amity.edu",
        "status": "State Private University (UGC Sec. 2(f))",
        "programs": "B.Tech, BCA, MCA in AI, ML & Data Analytics",
        "research": "Innovation/incubation spaces & applied AI groups",
        "infrastructure": "Modern Delhi-NCR campus labs (exact GPU count: Not publicly verified)",
        "industry": "Strong NCR corporate networking & recruiter access",
        "digital": "Amity Online degree ecosystem & digital LMS",
        "accreditation": "NAAC A+; NIRF 2025 Engg Rank 37 (Noida)",
        "scores": (4, 3, 4, 4, 4, 4),
        "sources": "https://www.amity.edu; https://www.nirfindia.org; https://www.ugc.gov.in",
        "notes": "Broad AI/CS catalog spanning engineering, BCA, MCA, and online programs.",
    },
    {
        "name": "SASTRA Deemed University",
        "state": "Tamil Nadu",
        "city": "Thanjavur",
        "website": "https://www.sastra.edu",
        "status": "Deemed-to-be University (Private, UGC Sec. 3)",
        "programs": "CSE with AI, Data Science & Cyber Security specializations",
        "research": "Established engineering & computing research output",
        "infrastructure": "Solid academic labs (exact GPU count: Not publicly verified)",
        "industry": "Consistent engineering placement ecosystem",
        "digital": "Online/blended initiatives & campus LMS",
        "accreditation": "NIRF 2025 Engg Rank 40; NAAC grade: verify latest cycle",
        "scores": (4, 4, 3, 4, 3, 4),
        "sources": "https://www.sastra.edu; https://www.nirfindia.org; https://www.ugc.gov.in",
        "notes": "Strong engineering rigor and NIRF #40 ranking.",
    },
    {
        "name": "Siksha 'O' Anusandhan (SOA)",
        "state": "Odisha",
        "city": "Bhubaneswar",
        "website": "https://www.soa.ac.in",
        "status": "Deemed-to-be University (Private, UGC Sec. 3)",
        "programs": "B.Tech/M.Tech CSE with AI, ML & Data Science tracks",
        "research": "Multi-disciplinary research output across eng. & healthcare",
        "infrastructure": "Large residential campus & labs (GPU count: Not publicly verified)",
        "industry": "Active Eastern India placement ecosystem",
        "digital": "Standard digital LMS & e-learning resources",
        "accreditation": "NIRF 2025 Engg Rank 22",
        "scores": (4, 4, 3, 3, 3, 4),
        "sources": "https://www.soa.ac.in; https://www.nirfindia.org; https://www.ugc.gov.in",
        "notes": "High NIRF #22 Engineering standing in Eastern India.",
    },
    {
        "name": "SVKM's NMIMS Mumbai",
        "state": "Maharashtra",
        "city": "Mumbai",
        "website": "https://www.nmims.edu",
        "status": "Deemed-to-be University (Private, UGC Sec. 3)",
        "programs": "B.Tech AI & Data Science (STME); analytics/data tracks across campuses",
        "research": "Applied analytics & engineering faculty projects",
        "infrastructure": "Urban multi-campus labs (exact GPU count: Not publicly verified)",
        "industry": "Strong Mumbai corporate & BFSI analytics network",
        "digital": "NMIMS Global/online learning ecosystem & LMS",
        "accreditation": "NAAC A+ (CGPA 3.67); NIRF 2025 Univ Rank 52 / Engg band 101–150",
        "scores": (4, 3, 3, 4, 4, 4),
        "sources": "https://www.nmims.edu; https://www.nirfindia.org; https://www.ugc.gov.in",
        "notes": "Dedicated ABET-aligned AI & DS engineering curriculum plus major online reach.",
    },
    {
        "name": "KL University (Koneru Lakshmaiah Education Foundation)",
        "state": "Andhra Pradesh",
        "city": "Vaddeswaram",
        "website": "https://www.kluniversity.in",
        "status": "Deemed-to-be University (Private, UGC Sec. 3)",
        "programs": "Dedicated AI & Data Science (AI&DS) departments & B.Tech/M.Tech tracks",
        "research": "Active departmental AI/IoT/cloud research groups",
        "infrastructure": "Modern computing & coding labs (exact GPU count: Not publicly verified)",
        "industry": "Industry-certified tracks & active placement cell",
        "digital": "KLU Online degrees & digital LMS",
        "accreditation": "NIRF 2025 Engg Rank 34",
        "scores": (4, 3, 3, 4, 4, 4),
        "sources": "https://www.kluniversity.in; https://www.nirfindia.org; https://www.ugc.gov.in",
        "notes": "Dedicated AI&DS department aligned closely with AICTE emerging-tech structure.",
    },
    {
        "name": "Saveetha Institute of Medical & Technical Sciences (SIMATS)",
        "state": "Tamil Nadu",
        "city": "Chennai",
        "website": "https://www.saveetha.com",
        "status": "Deemed-to-be University (Private, UGC Sec. 3)",
        "programs": "Engineering AI/DS tracks + biomedical data analytics integration",
        "research": "High publication volume across medical & technical sciences",
        "infrastructure": "Multi-campus technical & medical labs (GPU count: Not publicly verified)",
        "industry": "Standard placement & hospital-tech linkages",
        "digital": "Digital LMS & blended assessment systems",
        "accreditation": "NAAC A++; NIRF 2025 Engg Rank 45 (SIMATS)",
        "scores": (3, 4, 3, 3, 3, 5),
        "sources": "https://www.saveetha.com; https://www.nirfindia.org; https://www.ugc.gov.in",
        "notes": "Interesting AI-in-healthcare intersection across medical and technical wings.",
    },
    {
        "name": "UPES Dehradun",
        "state": "Uttarakhand",
        "city": "Dehradun",
        "website": "https://www.upes.ac.in",
        "status": "State Private University (Uttarakhand Act 2003, UGC Sec. 2(f))",
        "programs": "B.Tech CSE AI/ML (Microsoft/Xebia), Data Science, BBA Data Science & AI",
        "research": "Applied domain research (energy, computing, sustainability)",
        "infrastructure": "Modern campus labs (exact GPU count: Not publicly verified)",
        "industry": "Named partnerships (Microsoft, Xebia, EY India) & active placements",
        "digital": "UPES Online programs & digital LMS",
        "accreditation": "NAAC A; NIRF 2025 Engg Rank 42 / Univ Rank 45",
        "scores": (4, 3, 3, 4, 4, 4),
        "sources": "https://www.upes.ac.in; https://www.nirfindia.org; https://www.ugc.gov.in",
        "notes": "Strong industry co-branded AI & Data Science tracks.",
    },
    {
        "name": "PES University",
        "state": "Karnataka",
        "city": "Bengaluru",
        "website": "https://pes.edu",
        "status": "State Private University (Karnataka Act 2013, UGC Sec. 2(f))",
        "programs": "B.Tech CSE (AI & ML), M.Tech Data Science & AI",
        "research": "Active CS/AI faculty research & Bengaluru innovation ties",
        "infrastructure": "Urban Bengaluru campus labs (exact GPU count: Not publicly verified)",
        "industry": "Strong Bengaluru tech recruiter proximity",
        "digital": "LMS & blended engineering instruction",
        "accreditation": "NAAC A+; NIRF Engg band 101–150",
        "scores": (4, 3, 3, 4, 3, 4),
        "sources": "https://pes.edu; https://www.nirfindia.org; https://www.ugc.gov.in",
        "notes": "Strong coding culture and location advantage in India's AI startup hub.",
    },
    {
        "name": "JAIN (Deemed-to-be University)",
        "state": "Karnataka",
        "city": "Bengaluru",
        "website": "https://www.jainuniversity.ac.in",
        "status": "Deemed-to-be University (Private, UGC Sec. 3)",
        "programs": "B.Tech CSE (AI & Data Engineering), B.Sc. & Online MCA Data Science/AI",
        "research": "Applied engineering & interdisciplinary computing",
        "infrastructure": "Modern urban labs (exact GPU count: Not publicly verified)",
        "industry": "Industry-aligned tech tracks & Bengaluru placement network",
        "digital": "Strong JAIN Online degree catalog (MCA Data Science/AI)",
        "accreditation": "NAAC A++ (CGPA 3.71)",
        "scores": (4, 3, 3, 3, 4, 5),
        "sources": "https://www.jainuniversity.ac.in; https://www.nirfindia.org; https://www.ugc.gov.in",
        "notes": "NAAC A++ accreditation and active online AI/Data Science program portfolio.",
    },
    {
        "name": "Bennett University",
        "state": "Uttar Pradesh",
        "city": "Greater Noida",
        "website": "https://www.bennett.edu.in",
        "status": "State Private University (UP Act 2016, UGC Sec. 2(f))",
        "programs": "Dedicated School of AI; B.Tech, M.Tech, BCA, B.Sc. in AI & DS",
        "research": "Dedicated AI/ML labs & growing research output",
        "infrastructure": "Specialized AI/ML labs (exact GPU count: Not publicly verified)",
        "industry": "Industry tie-ups & NCR corporate placements",
        "digital": "Standard digital LMS & online blended tools",
        "accreditation": "NAAC A+ (CGPA 3.48); NIRF 2025 Engg rank: Not listed in top list",
        "scores": (4, 3, 4, 3, 3, 4),
        "sources": "https://www.bennett.edu.in; https://www.nirfindia.org; https://www.ugc.gov.in",
        "notes": "Dedicated School of Artificial Intelligence gives strong curricular focus.",
    },
    {
        "name": "Christ (Deemed to be University)",
        "state": "Karnataka",
        "city": "Bengaluru",
        "website": "https://christuniversity.in",
        "status": "Deemed-to-be University (Private, UGC Sec. 3 & 12B)",
        "programs": "B.Sc. Data Science & AI, M.Sc. Data Science, international dual degrees",
        "research": "Emerging applied analytics & interdisciplinary computing",
        "infrastructure": "Modern campus IT setup (exact GPU count: Not publicly verified)",
        "industry": "Strong corporate placement network & global dual-degree MoUs",
        "digital": "LMS & blended teaching infrastructure",
        "accreditation": "NAAC A+ (Cycle 4)",
        "scores": (4, 3, 3, 3, 3, 4),
        "sources": "https://christuniversity.in; https://www.nirfindia.org; https://www.ugc.gov.in",
        "notes": "Strong multidisciplinary data science offerings and NAAC A+ standing.",
    },
    {
        "name": "Plaksha University",
        "state": "Punjab",
        "city": "Mohali",
        "website": "https://plaksha.edu.in",
        "status": "State Private University (Punjab Act 2021, UGC Sec. 2(f))",
        "programs": "Greenfield tech univ built around AI, Data Systems & modern engineering",
        "research": "Modern project-based AI/DS research labs (young institution)",
        "infrastructure": "New-age smart campus & makerspaces (exact GPU count: Not publicly verified)",
        "industry": "Founded & backed by global tech/business leaders",
        "digital": "Modern digital-first campus pedagogy",
        "accreditation": "UGC Sec. 2(f) recognized (new university; NAAC cycle: Not publicly verified)",
        "scores": (4, 3, 4, 4, 3, 1),
        "sources": "https://plaksha.edu.in; https://www.ugc.gov.in",
        "notes": "New greenfield AI-native university; lower accreditation score solely because it is awaiting first NAAC cycle.",
    },
]

assert len(UNIVERSITIES) == 25, f"Expected 25 universities, got {len(UNIVERSITIES)}"


def _style_header(ws, row_idx: int, num_cols: int, fill_hex: str = "1E3A5F") -> None:
    fill = PatternFill(start_color=fill_hex, end_color=fill_hex, fill_type="solid")
    font = Font(bold=True, color="FFFFFF", size=10)
    align = Alignment(horizontal="center", vertical="center", wrap_text=True)
    thin = Side(style="thin", color="CBD5E1")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    for col in range(1, num_cols + 1):
        cell = ws.cell(row=row_idx, column=col)
        cell.fill = fill
        cell.font = font
        cell.alignment = align
        cell.border = border
    ws.row_dimensions[row_idx].height = 28


def _style_body(ws, start_row: int, end_row: int, num_cols: int) -> None:
    thin = Side(style="thin", color="E2E8F0")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    zebra = PatternFill(start_color="F8FAFC", end_color="F8FAFC", fill_type="solid")
    for r in range(start_row, end_row + 1):
        for c in range(1, num_cols + 1):
            cell = ws.cell(row=r, column=c)
            cell.border = border
            cell.alignment = Alignment(vertical="top", wrap_text=True)
            cell.font = Font(size=9.5)
            if r % 2 == 1:
                cell.fill = zebra
        ws.row_dimensions[r].height = 38


def _auto_widths(ws, widths: list[int]) -> None:
    for idx, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(idx)].width = w


def build_workbook() -> Path:
    wb = openpyxl.Workbook()

    # Pre-compute totals in Python purely to sort Master List / Top Five display cleanly;
    # Criterion Scores sheet uses LIVE Excel formulas for all totals & ranks!
    enriched = []
    for u in UNIVERSITIES:
        p, r, inf, ind, dig, acc = u["scores"]
        total_5 = (
            p * WEIGHTS["programs"]
            + r * WEIGHTS["research"]
            + inf * WEIGHTS["infrastructure"]
            + ind * WEIGHTS["industry"]
            + dig * WEIGHTS["digital"]
            + acc * WEIGHTS["accreditation"]
        )
        enriched.append({**u, "total_5": round(total_5, 4), "total_100": round(total_5 * 20, 2)})
    enriched.sort(key=lambda x: (-x["total_5"], x["name"]))

    # ---------------- Sheet 1: Master List ----------------
    ws1 = wb.active
    ws1.title = "Master List"
    headers1 = [
        "Rank (Ref)",
        "University Name",
        "State",
        "City",
        "Official Website",
        "Verified Status (UGC / Non-Govt)",
        "AI / CS / Data Science Programs",
        "AI Research & Innovation",
        "Technology Infrastructure",
        "Industry Partnerships & Placements",
        "Digital Learning",
        "Accreditation (NAAC / NIRF)",
        "Weighted Score (/5)",
        "Weighted Score (/100)",
        "Access Date",
    ]
    ws1.append(headers1)
    _style_header(ws1, 1, len(headers1))

    for i, u in enumerate(enriched, start=1):
        cs_row = i + 1
        ws1.append([
            f"='Criterion Scores'!K{cs_row}",
            u["name"],
            u["state"],
            u["city"],
            u["website"],
            u["status"],
            u["programs"],
            u["research"],
            u["infrastructure"],
            u["industry"],
            u["digital"],
            u["accreditation"],
            f"='Criterion Scores'!I{cs_row}",
            f"='Criterion Scores'!J{cs_row}",
            ACCESS_DATE,
        ])
    _style_body(ws1, 2, 26, len(headers1))
    for r in range(2, 27):
        ws1.cell(r, 1).alignment = Alignment(horizontal="center", vertical="center")
        ws1.cell(r, 13).number_format = "0.00"
        ws1.cell(r, 14).number_format = "0.0"
        ws1.cell(r, 15).alignment = Alignment(horizontal="center", vertical="center")
    ws1.freeze_panes = "C2"
    _auto_widths(ws1, [9, 32, 14, 14, 28, 28, 32, 28, 28, 28, 26, 26, 13, 13, 12])

    # ---------------- Sheet 2: Methodology ----------------
    ws2 = wb.create_sheet("Methodology")
    ws2.append(["Criterion", "Weight", "Score 0", "Score 1", "Score 2", "Score 3", "Score 4", "Score 5"])
    _style_header(ws2, 1, 8)
    rubric_rows = [
        [
            "AI/CS/Data Science Programs",
            0.30,
            "Not publicly verified",
            "Minimal computing courses only",
            "Basic CS/IT with minimal AI electives",
            "Core CS/CSE with formal AI/DS electives",
            "Dedicated B.Tech/BS AI/DS/ML or PG tracks",
            "Multiple dedicated UG + PG + research programs in AI/ML/DS",
        ],
        [
            "AI Research & Innovation",
            0.20,
            "Not publicly verified",
            "Minimal public AI research evidence",
            "Early-stage / emerging research focus",
            "Active departmental AI/ML labs & output",
            "Dedicated AI/DS centres & strong NIRF/IoE indicators",
            "Globally recognized AI centres (CVIT/LTRC/DSAI) & deep PhD ecosystem",
        ],
        [
            "Technology Infrastructure",
            0.20,
            "Not publicly verified",
            "Minimal public IT info",
            "Basic IT labs publicly documented",
            "Standard CS labs & Wi-Fi campus; HPC unverified",
            "Dedicated AI/ML labs & modern digital/cloud setup",
            "Documented HPC/GPU supercomputing & industry labs campus-wide",
        ],
        [
            "Industry Partnerships & Placements",
            0.15,
            "Not publicly verified",
            "Minimal public evidence",
            "Limited partnership details",
            "Standard placement cell & some MoUs",
            "Multiple named tech partners & active internship pipeline",
            "Deep multi-company tech alliances + consistently strong tech placement ecosystem",
        ],
        [
            "Digital Learning",
            0.10,
            "Not publicly verified",
            "Minimal evidence",
            "Limited public info",
            "Standard digital LMS / blended learning",
            "Active online/hybrid degrees or virtual labs",
            "Comprehensive online/WILP/hybrid ecosystem + virtual labs & LMS",
        ],
        [
            "Accreditation (NAAC / NIRF)",
            0.05,
            "Not publicly verified",
            "UGC recognized only (new greenfield univ awaiting cycle)",
            "UGC + NIRF 101-200 or pending cycle",
            "NAAC A or NIRF 51-100",
            "NAAC A+ or NIRF 21-50",
            "NAAC A++ or NIRF Top 20 Engg / Top 25 Univ",
        ],
    ]
    for rr in rubric_rows:
        ws2.append(rr)
    ws2.append(["TOTAL WEIGHT", "=SUM(B2:B7)", "", "", "", "", "", ""])
    _style_body(ws2, 2, 8, 8)
    for r in range(2, 9):
        ws2.cell(r, 2).number_format = "0%"
        ws2.cell(r, 2).alignment = Alignment(horizontal="center", vertical="center")
    ws2.cell(8, 1).font = Font(bold=True)
    ws2.cell(8, 2).font = Font(bold=True)
    ws2.row_dimensions[2].height = 48
    for r in range(3, 8):
        ws2.row_dimensions[r].height = 48
    ws2.append([])
    ws2.append(["Eligibility Rule:", "Only UGC-recognized Private Universities (Sec. 2(f)) and Private/Not-for-Profit Deemed-to-be Universities (Sec. 3). All IITs, NITs, Central Universities, and State Government Universities are strictly excluded."])
    ws2.append(["Integrity Rule:", "Every university homepage URL returned HTTP 200 on 2026-12-27. Specific NIRF 2025 ranks were cross-checked via public search (deep nirfindia.org table returned HTTP 403 to bots). Exact GPU counts, audited salaries, and unconfirmed NAAC cycles are honestly labeled 'Not publicly verified'."])
    ws2.append(["Formula Used:", "Weighted Total (/5) = SUMPRODUCT(Scores, Weights). Weighted Score (/100) = Total (/5) * 20. Rank = RANK(Total, $I$2:$I$26)."])
    _auto_widths(ws2, [28, 10, 20, 22, 22, 24, 26, 30])

    # ---------------- Sheet 3: Criterion Scores (LIVE FORMULAS) ----------------
    ws3 = wb.create_sheet("Criterion Scores")
    ws3.append([
        "University Name",
        "Status",
        "Programs (30%)",
        "Research & Innov. (20%)",
        "Tech Infra (20%)",
        "Industry & Plac. (15%)",
        "Digital Learning (10%)",
        "Accreditation (5%)",
        "Weighted Total (/5)",
        "Weighted Score (/100)",
        "Rank",
    ])
    _style_header(ws3, 1, 11)
    for i, u in enumerate(enriched, start=2):
        p, r, inf, ind, dig, acc = u["scores"]
        ws3.append([
            u["name"],
            u["status"],
            p,
            r,
            inf,
            ind,
            dig,
            acc,
            f"=SUMPRODUCT(C{i}:H{i},Methodology!$B$2:$B$7)",
            f"=I{i}*20",
            f"=RANK(I{i},$I$2:$I$26,0)",
        ])
    # Add summary average row
    ws3.append([
        "AVERAGE (25 Universities)",
        "",
        "=AVERAGE(C2:C26)",
        "=AVERAGE(D2:D26)",
        "=AVERAGE(E2:E26)",
        "=AVERAGE(F2:F26)",
        "=AVERAGE(G2:G26)",
        "=AVERAGE(H2:H26)",
        "=AVERAGE(I2:I26)",
        "=AVERAGE(J2:J26)",
        "",
    ])
    _style_body(ws3, 2, 27, 11)
    for r in range(2, 28):
        ws3.row_dimensions[r].height = 24
        for c in range(3, 9):
            ws3.cell(r, c).alignment = Alignment(horizontal="center", vertical="center")
            if r == 27:
                ws3.cell(r, c).number_format = "0.00"
        ws3.cell(r, 9).number_format = "0.00"
        ws3.cell(r, 9).alignment = Alignment(horizontal="center", vertical="center")
        ws3.cell(r, 10).number_format = "0.0"
        ws3.cell(r, 10).alignment = Alignment(horizontal="center", vertical="center")
        ws3.cell(r, 11).alignment = Alignment(horizontal="center", vertical="center")
    ws3.cell(27, 1).font = Font(bold=True)
    ws3.cell(27, 9).font = Font(bold=True)
    ws3.cell(27, 10).font = Font(bold=True)
    ws3.freeze_panes = "B2"
    _auto_widths(ws3, [38, 30, 12, 14, 12, 14, 13, 12, 15, 16, 8])

    # ---------------- Sheet 4: Top Five ----------------
    ws4 = wb.create_sheet("Top Five")
    ws4.append(["Rank", "University Name", "Weighted Score (/5)", "Weighted Score (/100)", "Status", "Why It Leads (AI-Enabled Campus Fit)"])
    _style_header(ws4, 1, 6)
    why_map = {
        "BITS Pilani (Birla Institute of Technology & Science)": (
            "Leads through the rare combination of NIRF 2025 Engineering #11, mandatory Practice School industry immersion, "
            "and India's largest university WILP digital ecosystem. Ideal anchor partner for both on-campus and working-professional on-device AI."
        ),
        "IIIT Hyderabad (International Institute of Information Technology)": (
            "India's benchmark AI research deemed university (not-for-profit PPP), home to CVIT and LTRC research centres. "
            "Its dual-degree research culture and deep ML/CV/NLP talent make it a premier fit for cutting-edge AI campus pilots."
        ),
        "IIIT Bangalore (International Institute of Information Technology)": (
            "Dedicated Department of Data Science & AI (DSAI), strong Bengaluru industry ecosystem, and extensive online/executive AI programs. "
            "Combines academic rigor (Sec. 3 & 12B) with proven digital delivery at scale."
        ),
        "VIT Vellore (Vellore Institute of Technology)": (
            "Offers dedicated B.Tech tracks explicitly in AI & Data Science, AI & ML, and Data Science, backed by NAAC A++ and NIRF 2025 Engg #16. "
            "Massive student scale makes on-device AI uniquely valuable for cutting cloud LLM API costs."
        ),
        "SRMIST Chennai (SRM Institute of Science and Technology)": (
            "Combines NAAC A++ accreditation, NIRF 2025 Engg #14, dedicated AI/DS UG & PG programs, and a multi-campus digital footprint. "
            "Well positioned for large-scale deployment of privacy-preserving campus assistants."
        ),
    }
    for i, u in enumerate(enriched[:5], start=1):
        ws4.append([
            i,
            u["name"],
            u["total_5"],
            u["total_100"],
            u["status"],
            why_map.get(u["name"], u["notes"]),
        ])
    _style_body(ws4, 2, 6, 6)
    for r in range(2, 7):
        ws4.row_dimensions[r].height = 68
        ws4.cell(r, 1).alignment = Alignment(horizontal="center", vertical="center")
        ws4.cell(r, 3).number_format = "0.00"
        ws4.cell(r, 3).alignment = Alignment(horizontal="center", vertical="center")
        ws4.cell(r, 4).number_format = "0.0"
        ws4.cell(r, 4).alignment = Alignment(horizontal="center", vertical="center")
    _auto_widths(ws4, [7, 36, 15, 16, 30, 62])

    # ---------------- Sheet 5: Sources and Verification Notes ----------------
    ws5 = wb.create_sheet("Sources and Verification Notes")
    ws5.append(["University / Portal", "Verified URL(s) Opened", "HTTP Check (2026-12-27)", "Access Date", "Verification & Honesty Notes"])
    _style_header(ws5, 1, 5)
    for u in enriched:
        ws5.append([
            u["name"],
            u["sources"],
            "HTTP 200 (official site verified)",
            ACCESS_DATE,
            u["notes"] + " Exact GPU counts & audited salary medians: Not publicly verified.",
        ])
    # Document excluded sites & portals honestly
    ws5.append([
        "UGC Portal",
        "https://www.ugc.gov.in",
        "HTTP 200",
        ACCESS_DATE,
        "Used to cross-check Section 2(f) Private & Section 3 Deemed-to-be university regulatory framework.",
    ])
    ws5.append([
        "NIRF Portal",
        "https://www.nirfindia.org",
        "HTTP 200 (deep table: HTTP 403 to bots)",
        ACCESS_DATE,
        "Homepage returned HTTP 200; specific NIRF 2025 Engineering/University ranks cross-checked via public search indexing nirfindia.org (deep Ranking HTML returned HTTP 403 to automated HTTP clients).",
    ])
    ws5.append([
        "EXCLUDED: KIIT Bhubaneswar",
        "https://kiit.ac.in",
        "HTTP 403 initial / HTTP 200 browser-UA recheck",
        ACCESS_DATE,
        "Initially returned HTTP 403 without browser UA; confirmed HTTP 200 on 2026-12-27 recheck. Kept excluded to avoid churning the frozen Top 25 list.",
    ])
    ws5.append([
        "EXCLUDED: Ashoka University",
        "https://www.ashoka.edu.in",
        "HTTP 403 initial / HTTP 200 browser-UA recheck",
        ACCESS_DATE,
        "Initially returned HTTP 403 without browser UA; confirmed HTTP 200 on 2026-12-27 recheck. Kept excluded to avoid churning the frozen Top 25 list.",
    ])
    _style_body(ws5, 2, 30, 5)
    _auto_widths(ws5, [34, 48, 28, 13, 56])

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    wb.save(OUTPUT_PATH)
    print(f"Saved Excel workbook: {OUTPUT_PATH}")
    print("Top 5 by weighted formula score:")
    for i, u in enumerate(enriched[:5], start=1):
        print(f"  {i}. {u['name']} — {u['total_5']:.2f}/5 ({u['total_100']:.1f}/100)")


if __name__ == "__main__":
    build_workbook()
