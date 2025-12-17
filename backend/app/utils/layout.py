from typing import List
from ..models import LayoutBlock


def extract_layout_blocks(text: str) -> List[LayoutBlock]:
    """
    Extract layout blocks from text based on formatting patterns.
    
    Identifies titles (uppercase short lines), list items (starting with -)
    and paragraphs (everything else).
    
    Args:
        text: The cleaned text to analyze
        
    Returns:
        List of LayoutBlock objects
    """
    blocks: List[LayoutBlock] = []
    
    for line in text.split("\n"):
        stripped_line = line.strip()
        if not stripped_line:
            continue
        
        if stripped_line.isupper() and len(stripped_line) < 80:
            blocks.append(LayoutBlock(
                block_type="title",
                content=stripped_line
            ))
        elif stripped_line.startswith("-"):
            blocks.append(LayoutBlock(
                block_type="list",
                content=stripped_line[1:].strip()
            ))
        elif stripped_line.startswith("•"):
            blocks.append(LayoutBlock(
                block_type="list",
                content=stripped_line[1:].strip()
            ))
        else:
            blocks.append(LayoutBlock(
                block_type="paragraph",
                content=stripped_line
            ))
    
    return blocks


def render_html(blocks: List[LayoutBlock], use_translated: bool = True) -> str:
    """
    Render layout blocks as HTML.
    
    Args:
        blocks: List of LayoutBlock objects
        use_translated: Whether to use translated content if available
        
    Returns:
        HTML string representation
    """
    html_parts = []
    list_open = False
    
    for block in blocks:
        content = block.translated_content if use_translated and block.translated_content else block.content
        
        if block.block_type == "list":
            if not list_open:
                html_parts.append("<ul>")
                list_open = True
            html_parts.append(f"  <li>{content}</li>")
        else:
            if list_open:
                html_parts.append("</ul>")
                list_open = False
            
            if block.block_type == "title":
                html_parts.append(f"<h1>{content}</h1>")
            elif block.block_type == "paragraph":
                html_parts.append(f"<p>{content}</p>")
    
    if list_open:
        html_parts.append("</ul>")
    
    return "\n".join(html_parts)

