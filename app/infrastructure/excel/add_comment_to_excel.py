from openpyxl.comments import Comment

STANDARD_WIDTH = 350
STANDARD_HEIGHT = 250

def add_comment_to_excel(cell, text: str):
    comment = Comment(text, 'ACA UNAM')
    # w, h = auto_comment_size(text)
    comment.width = STANDARD_WIDTH
    comment.height = STANDARD_HEIGHT
    comment.visible = False
    cell.comment = comment
