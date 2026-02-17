from openpyxl.comments import Comment
from openpyxl.worksheet.worksheet import Worksheet

STANDARD_WIDTH = 300
STANDARD_HEIGHT = 120

def auto_comment_size(text: str):
    lines = text.count("\n") + 1
    max_len = max(len(line) for line in text.split("\n"))

    width = min(500, max(120, max_len * 7))
    height = min(400, max(50, lines * 20))

    return width, height

def add_comment_to_excel(cell, text: str):
    comment = Comment(text, 'ACA UNAM')
    # w, h = auto_comment_size(text)
    comment.width = STANDARD_WIDTH
    comment.height = STANDARD_HEIGHT
    cell.comment = comment
