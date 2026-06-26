from enum import Enum
from htmlnode import LeafNode, ParentNode
from pathlib import Path
import os
import copy
import re

class TextType(Enum):
	PLAIN = "Plain"
	BOLD = "Bold text"
	ITALIC = "Italic text"
	CODE = "Code text"
	LINK = "Link"
	IMAGE = "Image"

class BlockType(Enum):
	PARAGRAPH = "Paragraph"
	HEADING = "Heading"
	CODE = "Code"
	QUOTE = "Quote"
	UNORDERED_LIST = "Unordered list"
	ORDERED_LIST = "Ordered list"

class TextNode:
	def __init__(self, text, text_type, url=None):
		self.text = text
		self.text_type = text_type
		self.url = url

	def __eq__(self, other):
		if self.text != other.text:
			return False
		if self.text_type != other.text_type:
			return False
		if self.url != other.url:
			return False
		return True

	def __repr__(self):
		return f"TextNode({self.text}, {self.text_type}, {self.url})"

def text_node_to_html_node(text_node: TextNode) -> LeafNode:
	if text_node.text_type == TextType.PLAIN:
		temp = LeafNode(None, text_node.text)
		return temp
	if text_node.text_type == TextType.BOLD:
		temp = LeafNode("b", text_node.text)
		return temp
	if text_node.text_type == TextType.ITALIC:
		temp = LeafNode("i", text_node.text)
		return temp
	if text_node.text_type == TextType.CODE:
		temp = LeafNode("code", text_node.text)
		return temp
	if text_node.text_type == TextType.LINK:
		temp = LeafNode("a", text_node.text, {"href": text_node.url})
		return temp
	if text_node.text_type == TextType.IMAGE:
		temp = LeafNode("img", "", {"src": text_node.url, "alt":text_node.text})
		return temp
	raise ValueError(f"invalid text type: {text_node.text_type}")

def split_nodes_delimiter(old_nodes: list[TextNode], delimiter: str, text_type: TextType) -> list[TextNode]:
	new_nodes = []
	for node in old_nodes:
		if node.text_type != TextType.PLAIN:
			new_nodes.append(node)
			continue
		if (node.text.count(delimiter) % 2) != 0:
			raise Exception("Invalid Markdown syntax.")
		parts = node.text.split(delimiter)
		for j, part in enumerate(parts):
			if part == "":
				continue
			if j%2 == 0:
				new_nodes.append(TextNode(part, TextType.PLAIN))
			else:
				new_nodes.append(TextNode(part, text_type))
	return new_nodes

def extract_markdown_images(text):
	matches = re.findall(r"!\[([^\[\]]*)\]\(([^\(\)]*)\)", text)
	return matches

def extract_markdown_links(text):
	matches = re.findall(r"(?<!!)\[([^\[\]]*)\]\(([^\(\)]*)\)", text)
	return matches

def split_nodes_image(old_nodes: list[TextNode]) -> list[TextNode]:
	new_nodes = []
	for node in old_nodes:
		if node.text_type != TextType.PLAIN:
			new_nodes.append(node)
			continue
		remaining_text = node.text
		parts = extract_markdown_images(node.text)
		for part in parts:
			sections = remaining_text.split(f"![{part[0]}]({part[1]})", 1)
			if sections[0] != "":
				new_nodes.append(TextNode(sections[0], TextType.PLAIN))
			new_nodes.append(TextNode(part[0], TextType.IMAGE, part[1]))
			remaining_text = sections[1]
		if remaining_text != "":
			new_nodes.append(TextNode(remaining_text, TextType.PLAIN))
	return new_nodes

def split_nodes_link(old_nodes: list[TextNode]) -> list[TextNode]:
	new_nodes = []
	for node in old_nodes:
		if node.text_type != TextType.PLAIN:
			new_nodes.append(node)
			continue
		remaining_text = node.text
		parts = extract_markdown_links(node.text)
		for part in parts:
			sections = remaining_text.split(f"[{part[0]}]({part[1]})", 1)
			if sections[0] != "":
				new_nodes.append(TextNode(sections[0], TextType.PLAIN))
			new_nodes.append(TextNode(part[0], TextType.LINK, part[1]))
			remaining_text = sections[1]
		if remaining_text != "":
			new_nodes.append(TextNode(remaining_text, TextType.PLAIN))
	return new_nodes

def text_to_textnodes(text):
	temp = [TextNode(text, TextType.PLAIN)]
	temp = split_nodes_delimiter(temp, "**", TextType.BOLD)
	temp = split_nodes_delimiter(temp, "_", TextType.ITALIC)
	temp = split_nodes_delimiter(temp, "`", TextType.CODE)
	temp = split_nodes_image(temp)
	temp = split_nodes_link(temp)
	return temp

def markdown_to_blocks(markdown):
	temp = []
	matches = markdown.split("\n\n")
	for match in matches:
		match = match.strip()
		if match != "":
			temp.append(match)
	return temp


def block_to_block_type(markdown):
	if markdown.startswith(("# ", "## ", "### ", "#### ", "##### ", "###### ")):
		return BlockType.HEADING

	lines = markdown.split("\n")
	if len(lines) > 1 and lines[0].startswith("```") and lines[-1].startswith("```"):
		return BlockType.CODE

	if markdown.startswith(">"):
		for line in lines:
			if not line.startswith(">"):
				return BlockType.PARAGRAPH
		return BlockType.QUOTE

	if markdown.startswith("- "):
		for line in lines:
			if not line.startswith("- "):
				return BlockType.PARAGRAPH
		return BlockType.UNORDERED_LIST

	if markdown.startswith("1. "):
		i = 1
		for line in lines:
			if not line.startswith(f"{i}. "):
				return BlockType.PARAGRAPH
			i += 1
		return BlockType.ORDERED_LIST

	return BlockType.PARAGRAPH

def markdown_to_html_node(markdown):
	blocks = markdown_to_blocks(markdown)
	list_of_block_nodes = []
	for block in blocks:
		type = block_to_block_type(block)
		if type == BlockType.CODE:
			text = block[3:-3].lstrip("\n")
			text_node = TextNode(text, TextType.PLAIN)
			raw_node = text_node_to_html_node(text_node)
			parent_node = ParentNode("code", [raw_node])
			grandparent_node = ParentNode("pre", [parent_node])
			list_of_block_nodes.append(grandparent_node)
		else:
			if type == BlockType.PARAGRAPH:
				parent_node = paragraph_to_html(block)
			elif type == BlockType.HEADING:
				parent_node = heading_to_html(block)
			elif type == BlockType.QUOTE:
				parent_node = quote_to_html(block)
			elif type == BlockType.UNORDERED_LIST:
				parent_node = unordered_to_html(block)
			elif type == BlockType.ORDERED_LIST:
				parent_node = ordered_to_html(block)

			list_of_block_nodes.append(parent_node)
	return ParentNode("div", list_of_block_nodes)

def paragraph_to_html(block):
		lines = block.split("\n")
		paragraph = " ".join(lines)
		result = text_to_children(paragraph)
		return ParentNode("p", result)

def heading_to_html(block):
		level = 0
		for char in block:
			if char == "#":
				level += 1
			else:
				break
		text = block[level + 1:]
		result = text_to_children(text)
		return ParentNode(f"h{level}", result)

def quote_to_html(block):
		lines = block.split("\n")
		temp = []
		for i in lines:
			temp.append(i[2:])
		paragraph = " ".join(temp)
		result = text_to_children(paragraph)
		return ParentNode("blockquote", result)

def unordered_to_html(block):
		lines = block.split("\n")
		temp = []
		for i in lines:
			proper_line = i[2:]
			small_result = text_to_children(proper_line)
			list_node = ParentNode("li", small_result)
			temp.append(list_node)
		return ParentNode("ul", temp)

def ordered_to_html(block):
		lines = block.split("\n")
		temp = []
		for i in lines:
			proper_line = i.split(". ", 1)[1]
			small_result = text_to_children(proper_line)
			list_node = ParentNode("li", small_result)
			temp.append(list_node)
		return ParentNode("ol", temp)

def text_to_children(text):
		temp = text_to_textnodes(text)
		result = []
		for i in temp:
			result.append(text_node_to_html_node(i))
		return result

def type_to_tag(type):
	if type == BlockType.PARAGRAPH:
		return "<p>"
	if type == BlockType.HEADING:
		return "<h1>"
	if type == BlockType.CODE:
		return "<pre><code>"
	if type == BlockType.QUOTE:
		return "<blockquote>"
	if type == BlockType.UNORDERED_LIST:
		return "<ul><li>"
	if type == BlockType.ORDERED_LIST:
		return "<ol><li>"

def extract_title(markdown):
	text = markdown.split("\n")
	for item in text:
		if item.startswith("# "):
			return item[2:]
	raise Exception("No h1 header")

def generate_page(from_path, template_path, dest_path, basepath):
	print(f"Generating page from {from_path} to {dest_path} using {template_path}.")
	dest_dir = os.path.dirname(dest_path)
	if dest_dir != "":
		os.makedirs(dest_dir, exist_ok=True)

	with open(from_path, "r") as f:
		from_text = f.read()

	with open(template_path, "r") as f:
		template_text = f.read()

	temp = markdown_to_html_node(from_text)
	HTML_string = temp.to_html()

	title = extract_title(from_text)
	template_text = template_text.replace("{{ Title }}", title)
	template_text = template_text.replace("{{ Content }}", HTML_string)
	template_text = template_text.replace('href="/', f'href="{basepath}')
	template_text = template_text.replace('src="/', f'src="{basepath}')

	with open(dest_path, "w") as f:
		f.write(template_text)

def generate_pages_recursive(dir_path_content, template_path, dest_dir_path, basepath):
	contents = os.listdir(dir_path_content)
	for content in contents:
		from_path = os.path.join(dir_path_content, content)
		dest_path = os.path.join(dest_dir_path, content)
		if os.path.isfile(from_path):
			dest_path = Path(dest_path).with_suffix(".html")
			generate_page(from_path, template_path, dest_path, basepath)
		else:
			generate_pages_recursive(from_path, template_path, dest_path, basepath)
