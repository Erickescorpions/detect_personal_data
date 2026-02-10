from openpyxl.comments import Comment
from openpyxl.worksheet.worksheet import Worksheet

def auto_comment_size(text: str):
    lines = text.count("\n") + 1
    max_len = max(len(line) for line in text.split("\n"))

    width = min(500, max(120, max_len * 7))
    height = min(300, max(50, lines * 20))

    return width, height

def add_comment_to_excel(ws: Worksheet, row: int, col: int, text: str):
    cell = ws.cell(row=row + 15, column=col)
    comment = Comment(text, 'ACA UNAM')
    w, h = auto_comment_size(text)
    comment.width = w
    comment.height = h
    cell.comment = comment
