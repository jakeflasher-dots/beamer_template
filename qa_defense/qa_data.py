"""
Complete 102-Page Oral Defense Q&A Dataset (`Pages 1–102` of `final_defense_slides.pdf`).

Every page maps 1-to-1 to a sharp, realistic PhD Defense Committee Question
and a crisp, quantitative, natural spoken Candidate Answer in the unified
`Opening (1–5) -> Part I GPUsim (6–44) -> Part II Tab-RD (45–68) -> Part III VitaBeta (69–99) -> Synthesis & Closing (100–102)` progression.
"""

from qa_slice_01_44 import QA_SLICE_01_44
from qa_slice_45_68 import QA_SLICE_45_68
from qa_slice_69_102 import QA_SLICE_69_102

QA_ENTRIES = QA_SLICE_01_44 + QA_SLICE_45_68 + QA_SLICE_69_102
