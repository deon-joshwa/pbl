from pptx import Presentation

prs = Presentation(r'C:\Users\DEON\Downloads\Smart_Water_Distribution_Presentation_v2.pptx')
for i, slide in enumerate(prs.slides):
    print(f'=== Slide {i+1} ===')
    for shape in slide.shapes:
        if shape.has_text_frame:
            for para in shape.text_frame.paragraphs:
                text = para.text.strip()
                if text:
                    print(f'  {text}')
        if shape.has_table:
            table = shape.table
            for row_idx in range(len(table.rows)):
                row = table.rows[row_idx]
                cells = [row.cells[j].text for j in range(len(row.cells))]
                print(f'  TABLE: {" | ".join(cells)}')
    print()