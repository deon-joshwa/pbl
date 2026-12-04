from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE


def copy_slide_content(source_slide, target_slide):
    """Copy all shapes from source slide to target slide"""
    for shape in source_slide.shapes:
        if shape.has_text_frame:
            # Skip shapes with empty text
            has_content = False
            for para in shape.text_frame.paragraphs:
                if para.text.strip():
                    has_content = True
                    break
            if not has_content:
                continue
                
            txBox = target_slide.shapes.add_textbox(
                shape.left, shape.top, shape.width, shape.height
            )
            tf = txBox.text_frame
            tf.word_wrap = shape.text_frame.word_wrap
            
            for i, para in enumerate(shape.text_frame.paragraphs):
                if i == 0:
                    p = tf.paragraphs[0]
                else:
                    p = tf.add_paragraph()
                p.alignment = para.alignment
                p.level = para.level
                p.space_before = para.space_before
                p.space_after = para.space_after
                
                # Copy runs (formatting) - don't set p.text as it creates a run
                first_run = True
                for run in para.runs:
                    if first_run and i == 0 and len(tf.paragraphs) == 1 and len(p.runs) == 0:
                        # Use the existing first run of the first paragraph
                        new_run = p.runs[0] if p.runs else p.add_run()
                        first_run = False
                    else:
                        new_run = p.add_run()
                    new_run.text = run.text
                    new_run.font.bold = run.font.bold
                    new_run.font.italic = run.font.italic
                    new_run.font.underline = run.font.underline
                    new_run.font.size = run.font.size
                    new_run.font.name = run.font.name
                    if run.font.color.rgb:
                        new_run.font.color.rgb = run.font.color.rgb
                
                # If paragraph has no runs but has text, set it directly
                if len(p.runs) == 0 and para.text:
                    p.text = para.text
                        
        elif shape.has_table:
            rows = len(shape.table.rows)
            cols = len(shape.table.columns)
            table_shape = target_slide.shapes.add_table(
                rows, cols, shape.left, shape.top, shape.width, shape.height
            )
            table = table_shape.table
            
            for r in range(rows):
                for c in range(cols):
                    source_cell = shape.table.cell(r, c)
                    target_cell = table.cell(r, c)
                    target_cell.text = source_cell.text
                    for para in target_cell.text_frame.paragraphs:
                        for run in para.runs:
                            run.font.size = Pt(12)
                            run.font.name = 'Calibri'


def create_ideation_slide(slide):
    """Create the Ideation slide"""
    # Title
    title_box = slide.shapes.add_textbox(Inches(0.5), Inches(0.3), Inches(12), Inches(0.8))
    tf = title_box.text_frame
    p = tf.paragraphs[0]
    p.text = "03  ·  IDEATION"
    p.font.size = Pt(32)
    p.font.bold = True
    p.font.color.rgb = RGBColor(0x00, 0x33, 0x66)
    p.alignment = PP_ALIGN.LEFT
    
    # Subtitle
    sub_box = slide.shapes.add_textbox(Inches(0.5), Inches(1.0), Inches(12), Inches(0.5))
    tf = sub_box.text_frame
    p = tf.paragraphs[0]
    p.text = "Exploring multiple approaches before finalizing the concept"
    p.font.size = Pt(18)
    p.font.color.rgb = RGBColor(0x66, 0x66, 0x66)
    
    # Left column: Ideas Explored
    left_box = slide.shapes.add_textbox(Inches(0.5), Inches(1.8), Inches(5.8), Inches(5.5))
    tf = left_box.text_frame
    tf.word_wrap = True
    
    p = tf.paragraphs[0]
    p.text = "IDEAS EXPLORED"
    p.font.size = Pt(20)
    p.font.bold = True
    p.font.color.rgb = RGBColor(0x00, 0x33, 0x66)
    
    ideas = [
        ("1. Centralized Call Centre", 
         "Single phone number for all wards; operators manually log and dispatch. Simple but creates bottleneck; no algorithmic prioritisation; audit trail depends on operator diligence."),
        ("2. Ward-Level Volunteer Network", 
         "Local volunteers coordinate via WhatsApp groups; low tech but informal, no central visibility, unfair across wards, no capacity matching or routing."),
        ("3. SMS-Based Request System", 
         "Residents SMS shortage details; automated parsing into queue. Low smartphone dependency but limited structured data; hard to capture vulnerability, volume, location accurately."),
        ("4. Mobile App with Live Tracking", 
         "Full-featured app with GPS tanker tracking, push notifications, payments. High value but out of scope — needs maps API, backend infra, driver app, payment gateway."),
        ("5. Web Portal + Algorithmic Core (SELECTED)", 
         "Resident web form → FIFO intake → max-heap priority → greedy tanker match → Dijkstra routing → append-only audit. Zero external APIs, pure Python DSA, runs offline, auditable by design.")
    ]
    
    for title, desc in ideas:
        p = tf.add_paragraph()
        p.text = title
        p.font.size = Pt(14)
        p.font.bold = True
        p.font.color.rgb = RGBColor(0x00, 0x33, 0x66)
        p.space_before = Pt(10)
        
        p = tf.add_paragraph()
        p.text = desc
        p.font.size = Pt(12)
        p.font.color.rgb = RGBColor(0x33, 0x33, 0x33)
        p.space_before = Pt(2)
    
    # Right column: Exploration & Finalized Concept
    right_box = slide.shapes.add_textbox(Inches(6.8), Inches(1.8), Inches(5.8), Inches(5.5))
    tf = right_box.text_frame
    tf.word_wrap = True
    
    p = tf.paragraphs[0]
    p.text = "EXPLORATION OF SELECTED IDEA"
    p.font.size = Pt(20)
    p.font.bold = True
    p.font.color.rgb = RGBColor(0x00, 0x33, 0x66)
    
    exploration = [
        ("Why Web Portal?",
         "Accessible on any device with browser; no app install; works on low-end phones; easy for MCC staff to operate from desktop."),
        ("Why FIFO Intake + Max-Heap Priority?",
         "FIFO guarantees fairness of arrival; heap enables dynamic re-ranking as wait time grows — deprivation cost from research paper [1]."),
        ("Why Greedy Allocation (First-Fit Decreasing)?",
         "Transparent, explainable to citizens; O(M log M + N·M) fast enough for 10–100 requests; optimal is NP-hard (bin packing)."),
        ("Why Dijkstra on Static Graph?",
         "No live GPS; 25-node Mangaluru ward graph seeded from OpenStreetMap distances; edge weights = road km; deterministic routes."),
        ("Why Append-Only Audit Log (Linked List)?",
         "Tamper-evident by design; O(1) append; chronological integrity; mirrors research [4] on transparency of wait times."),
        ("Why BST for History Search?",
         "Timestamp-indexed search for CSV exports and grievance lookup; O(log K) average; acknowledged worst-case O(K) in docs.")
    ]
    
    for title, desc in exploration:
        p = tf.add_paragraph()
        p.text = title
        p.font.size = Pt(14)
        p.font.bold = True
        p.font.color.rgb = RGBColor(0x00, 0x33, 0x66)
        p.space_before = Pt(10)
        
        p = tf.add_paragraph()
        p.text = desc
        p.font.size = Pt(12)
        p.font.color.rgb = RGBColor(0x33, 0x33, 0x33)
        p.space_before = Pt(2)
    
    # Finalized concept box at bottom
    final_box = slide.shapes.add_textbox(Inches(0.5), Inches(6.5), Inches(12), Inches(1.0))
    tf = final_box.text_frame
    tf.word_wrap = True
    
    p = tf.paragraphs[0]
    p.text = "FINALIZED CONCEPT / DESIGN"
    p.font.size = Pt(18)
    p.font.bold = True
    p.font.color.rgb = RGBColor(0x00, 0x66, 0x00)
    
    p = tf.add_paragraph()
    p.text = "AquaPriority — Web-based Smart Emergency Water Distribution & Shortage Management System"
    p.font.size = Pt(14)
    p.font.bold = True
    p.font.color.rgb = RGBColor(0x00, 0x66, 0x00)
    p.space_before = Pt(6)
    
    p = tf.add_paragraph()
    p.text = "Resident Portal (request + track)  →  Operator Portal (route + confirm)  →  Admin Dashboard (rank + allocate + audit)  →  Algorithms Page (7 DSA structures with worked examples)"
    p.font.size = Pt(13)
    p.font.color.rgb = RGBColor(0x33, 0x33, 0x33)
    
    # Footer
    footer_box = slide.shapes.add_textbox(Inches(0.5), Inches(7.2), Inches(12), Inches(0.3))
    tf = footer_box.text_frame
    p = tf.paragraphs[0]
    p.text = "Dept. of ICBS  |  St Joseph Engineering College, Mangaluru"
    p.font.size = Pt(10)
    p.font.color.rgb = RGBColor(0x99, 0x99, 0x99)
    p.alignment = PP_ALIGN.CENTER


def create_prototype_slide(slide):
    """Create the Prototype slide"""
    # Title
    title_box = slide.shapes.add_textbox(Inches(0.5), Inches(0.3), Inches(12), Inches(0.8))
    tf = title_box.text_frame
    p = tf.paragraphs[0]
    p.text = "10  ·  PROTOTYPE"
    p.font.size = Pt(32)
    p.font.bold = True
    p.font.color.rgb = RGBColor(0x00, 0x33, 0x66)
    p.alignment = PP_ALIGN.LEFT
    
    # Subtitle
    sub_box = slide.shapes.add_textbox(Inches(0.5), Inches(1.0), Inches(12), Inches(0.5))
    tf = sub_box.text_frame
    p = tf.paragraphs[0]
    p.text = "Final Design / Proof of Concept Model — AquaPriority Flask Web Application"
    p.font.size = Pt(18)
    p.font.color.rgb = RGBColor(0x66, 0x66, 0x66)
    
    # Three column layout for three portals
    col_width = Inches(3.8)
    col_gap = Inches(0.2)
    start_left = Inches(0.4)
    top = Inches(1.7)
    height = Inches(5.0)
    
    # Column 1: Resident Portal
    col1_box = slide.shapes.add_textbox(start_left, top, col_width, height)
    tf = col1_box.text_frame
    tf.word_wrap = True
    
    p = tf.paragraphs[0]
    p.text = "🏠 RESIDENT PORTAL"
    p.font.size = Pt(18)
    p.font.bold = True
    p.font.color.rgb = RGBColor(0x00, 0x33, 0x66)
    
    resident_features = [
        "Submit shortage request:",
        "  • Locality (10 Mangaluru wards)",
        "  • Household size & required volume (L)",
        "  • Days without supply, storage remaining",
        "  • Vulnerability tier (medical, elderly, infants)",
        "",
        "Status Tracker (5-step):",
        "  Requested → Prioritized → Dispatched",
        "  → En route → Fulfilled",
        "",
        "Request History:",
        "  All past submissions with delivery details",
        "  Timestamped audit trail visible"
    ]
    
    for feat in resident_features:
        p = tf.add_paragraph()
        p.text = feat
        p.font.size = Pt(12)
        p.font.color.rgb = RGBColor(0x33, 0x33, 0x33)
        if feat.startswith("  "):
            p.font.size = Pt(11)
        p.space_before = Pt(2)
    
    # Column 2: Operator Portal
    col2_left = start_left + col_width + col_gap
    col2_box = slide.shapes.add_textbox(col2_left, top, col_width, height)
    tf = col2_box.text_frame
    tf.word_wrap = True
    
    p = tf.paragraphs[0]
    p.text = "🚛 OPERATOR PORTAL"
    p.font.size = Pt(18)
    p.font.bold = True
    p.font.color.rgb = RGBColor(0x00, 0x33, 0x66)
    
    operator_features = [
        "Assigned Deliveries List:",
        "  • Request locality, planned volume",
        "  • Suggested route (step-by-step nodes)",
        "  • Distance (km) from depot",
        "",
        "Status Transitions (enforced):",
        "  Prioritized → Dispatched → En route",
        "  → Fulfilled (invalid transitions rejected)",
        "",
        "Delivery Confirmation:",
        "  • Actual volume delivered (≤ allocated)",
        "  • Recipient name + timestamp",
        "  • Auto-mirrors to request status"
    ]
    
    for feat in operator_features:
        p = tf.add_paragraph()
        p.text = feat
        p.font.size = Pt(12)
        p.font.color.rgb = RGBColor(0x33, 0x33, 0x33)
        if feat.startswith("  "):
            p.font.size = Pt(11)
        p.space_before = Pt(2)
    
    # Column 3: Admin Dashboard
    col3_left = col2_left + col_width + col_gap
    col3_box = slide.shapes.add_textbox(col3_left, top, col_width, height)
    tf = col3_box.text_frame
    tf.word_wrap = True
    
    p = tf.paragraphs[0]
    p.text = "📊 ADMIN DASHBOARD"
    p.font.size = Pt(18)
    p.font.bold = True
    p.font.color.rgb = RGBColor(0x00, 0x33, 0x66)
    
    admin_features = [
        "Stats Row:",
        "  Total / Pending / Active / Fulfilled",
        "  Fleet available / Litres delivered",
        "",
        "Ranked Request Board (Max-Heap):",
        "  Priority score, status, locality, volume, wait",
        "",
        "Intake Queue (FIFO):",
        "  Arrival order for fairness visibility",
        "",
        "Fleet Management:",
        "  3 tankers (3k/6k/10k L) — status toggle",
        "",
        "Allocation:",
        "  Auto (greedy + Dijkstra) / Manual",
        "  Partial fulfilment shown explicitly",
        "",
        "CSV Export:",
        "  Date-filtered audit report"
    ]
    
    for feat in admin_features:
        p = tf.add_paragraph()
        p.text = feat
        p.font.size = Pt(12)
        p.font.color.rgb = RGBColor(0x33, 0x33, 0x33)
        if feat.startswith("  "):
            p.font.size = Pt(11)
        p.space_before = Pt(2)
    
    # Bottom section: Technical Stack & Algorithms Page
    bottom_box = slide.shapes.add_textbox(Inches(0.5), Inches(6.8), Inches(12), Inches(1.2))
    tf = bottom_box.text_frame
    tf.word_wrap = True
    
    p = tf.paragraphs[0]
    p.text = "TECHNOLOGY STACK & ALGORITHMS PAGE"
    p.font.size = Pt(16)
    p.font.bold = True
    p.font.color.rgb = RGBColor(0x00, 0x33, 0x66)
    
    p = tf.add_paragraph()
    p.text = "Stack: Python Flask + SQLite + vanilla HTML/CSS/JS  |  No MySQL, Node, Map APIs  |  Data persists across restarts (aqua.db)"
    p.font.size = Pt(12)
    p.font.color.rgb = RGBColor(0x33, 0x33, 0x33)
    p.space_before = Pt(6)
    
    p = tf.add_paragraph()
    p.text = "Algorithms Page (/algorithms): All 7 DSA structures with purpose, complexity, worked examples (priority scores 18.7/13.7/10.4, greedy allocation 10k→B/6k→A/3k→C, Dijkstra sample) — labelled as simulated data"
    p.font.size = Pt(12)
    p.font.color.rgb = RGBColor(0x33, 0x33, 0x33)
    
    # Footer
    footer_box = slide.shapes.add_textbox(Inches(0.5), Inches(7.2), Inches(12), Inches(0.3))
    tf = footer_box.text_frame
    p = tf.paragraphs[0]
    p.text = "Dept. of ICBS  |  St Joseph Engineering College, Mangaluru"
    p.font.size = Pt(10)
    p.font.color.rgb = RGBColor(0x99, 0x99, 0x99)
    p.alignment = PP_ALIGN.CENTER


def fix_slide_numbers(prs):
    """Fix slide numbers in title texts after inserting new slides"""
    # Expected slide numbers for each slide index (0-based)
    # After adding Ideation (at index 3) and Prototype (at index 10)
    expected_numbers = [
        None,  # 0: Title - no number
        "01",  # 1: Problem Statement
        "02",  # 2: Objectives & Scope
        "03",  # 3: Ideation (NEW)
        "04",  # 4: Evidence - Global
        "05",  # 5: Evidence - India
        "06",  # 6: Evidence - Mangaluru
        "07",  # 7: Primary Research
        "08",  # 8: What the Survey Says
        "09",  # 9: System Design
        "10",  # 10: Prototype (NEW)
        "11",  # 11: DSA Mapping
        "12",  # 12: Worked Example
        "13",  # 13: Validation
        "14",  # 14: Conclusion
        None,  # 15: References - no number
        None,  # 16: Thank you - no number
    ]
    
    for slide_idx, slide in enumerate(prs.slides):
        if slide_idx >= len(expected_numbers):
            break
        new_num = expected_numbers[slide_idx]
        if new_num is None:
            continue
            
        # Find and update the title text (first text box with slide number pattern)
        for shape in slide.shapes:
            if shape.has_text_frame:
                for para in shape.text_frame.paragraphs:
                    text = para.text.strip()
                    # Match patterns like "01  ·  PROBLEM STATEMENT" or "03  ·  IDEATION"
                    import re
                    if re.match(r'^\d\d\s*[·•]\s', text):
                        # Replace the number prefix
                        new_text = re.sub(r'^\d\d', new_num, text)
                        # Update all runs in this paragraph
                        if para.runs:
                            # Clear existing runs and add new one
                            for run in para.runs:
                                run.text = ""
                            para.runs[0].text = new_text
                        else:
                            para.text = new_text
                        break  # Only fix the first matching paragraph per slide


# Load the original presentation
orig_prs = Presentation(r'C:\Users\DEON\Downloads\Smart_Water_Distribution_Presentation_v2.pptx')

# Create new presentation with same slide dimensions
new_prs = Presentation()
new_prs.slide_width = orig_prs.slide_width
new_prs.slide_height = orig_prs.slide_height

# Define slide order with new slides inserted
# Original: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15
# New:      1, 2, 3, NEW_Ideation, 4, 5, 6, 7, 8, 9, NEW_Prototype, 10, 11, 12, 13, 14, 15

slide_order = [
    (0, "Title"),
    (1, "Problem Statement"),
    (2, "Objectives & Scope"),
    ("NEW", "Ideation"),
    (3, "Evidence - Global"),
    (4, "Evidence - India"),
    (5, "Evidence - Mangaluru"),
    (6, "Primary Research"),
    (7, "What the Survey Says"),
    (8, "System Design"),
    ("NEW", "Prototype"),
    (9, "DSA Mapping"),
    (10, "Worked Example"),
    (11, "Validation"),
    (12, "Conclusion"),
    (13, "References"),
    (14, "Thank you"),
]

# Create each slide
for item in slide_order:
    if item[0] == "NEW":
        slide_type = item[1]
        slide_layout = new_prs.slide_layouts[6]  # Blank layout
        slide = new_prs.slides.add_slide(slide_layout)
        
        if slide_type == "Ideation":
            create_ideation_slide(slide)
        elif slide_type == "Prototype":
            create_prototype_slide(slide)
    else:
        idx = item[0]
        slide_layout = new_prs.slide_layouts[6]  # Blank layout
        slide = new_prs.slides.add_slide(slide_layout)
        copy_slide_content(orig_prs.slides[idx], slide)

# Fix slide numbers in titles after all slides are created
fix_slide_numbers(new_prs)

# Save
output_path = r'C:\Users\DEON\Downloads\Smart_Water_Distribution_Presentation_v3.pptx'
new_prs.save(output_path)
print(f"Saved to {output_path}")
print(f"Total slides: {len(new_prs.slides)}")