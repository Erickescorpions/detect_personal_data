from openpyxl.comments import Comment

STANDARD_WIDTH = 300
STANDARD_HEIGHT = 200

def add_comment_to_excel(cell, text: str):
    comment = Comment(text, 'ACA UNAM')
    # w, h = auto_comment_size(text)
    comment.width = STANDARD_WIDTH
    comment.height = STANDARD_HEIGHT
    comment.visible = False
    cell.comment = comment
