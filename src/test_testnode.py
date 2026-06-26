import unittest
from textnode import *

class TestTextNode(unittest.TestCase):
	def test_eq(self):
		node = TextNode("This is a text node", TextType.BOLD)
		node2 = TextNode("This is a text node", TextType.BOLD)
		self.assertEqual(node, node2)

	def test_eq_2(self):
		node = TextNode("This is also a text node", TextType.BOLD)
		node2 = TextNode("This is a text node", TextType.BOLD)
		self.assertNotEqual(node, node2)

	def test_eq_3(self):
		node = TextNode("This is a text node", TextType.BOLD)
		node2 = TextNode("This is a text node", TextType.ITALIC)
		self.assertNotEqual(node, node2)

	def test_url(self):
		node = TextNode("This is a node", TextType.BOLD, None)
		assert (node.url == None)

	def test_url_2(self):
		node = TextNode("This is a node", TextType.ITALIC)
		assert (node.url == None)

	def test_delimiter(self):
		node = TextNode("This is text with a `code block` word", TextType.PLAIN)
		new_nodes = split_nodes_delimiter([node], "`", TextType.CODE)
		self.assertEqual(new_nodes, [
    TextNode("This is text with a ", TextType.PLAIN),
    TextNode("code block", TextType.CODE),
    TextNode(" word", TextType.PLAIN),
])

	def test_extract_markdown_images(self):
		matches = extract_markdown_images("This is text with an ![image](https://i.imgur.com/zjjcJKZ.png)")
		self.assertListEqual([("image", "https://i.imgur.com/zjjcJKZ.png")], matches)

	def test_extract_markdown_links(self):
		matches = extract_markdown_links("This is text with a link [to boot dev](https://www.boot.dev) and [to youtube](https://www.youtube.com/@bootdotdev)")
		self.assertListEqual([("to boot dev", "https://www.boot.dev"), ("to youtube", "https://www.youtube.com/@bootdotdev")], matches)

	def test_split_images(self):
		node = TextNode("This is text with an ![image](https://i.imgur.com/zjjcJKZ.png) and another ![second image](https://i.imgur.com/3elNhQu.png)", TextType.PLAIN)
		new_nodes = split_nodes_image([node])
		self.assertListEqual(
        [
            TextNode("This is text with an ", TextType.PLAIN),
            TextNode("image", TextType.IMAGE, "https://i.imgur.com/zjjcJKZ.png"),
            TextNode(" and another ", TextType.PLAIN),
            TextNode(
                "second image", TextType.IMAGE, "https://i.imgur.com/3elNhQu.png"
            ),
        ],
        new_nodes,
    )

	def test_split_links(self):
		node = TextNode("This is text with a link [to boot dev](https://www.boot.dev) and [to youtube](https://www.youtube.com/@bootdotdev)", TextType.PLAIN)
		new_nodes = split_nodes_link([node])
		self.assertListEqual([TextNode("This is text with a link ", TextType.PLAIN),
     TextNode("to boot dev", TextType.LINK, "https://www.boot.dev"),
     TextNode(" and ", TextType.PLAIN),
     TextNode(
         "to youtube", TextType.LINK, "https://www.youtube.com/@bootdotdev"
     ),
 ], new_nodes)

	def test_text_to_textnodes(self):
		text = "This is **text** with an _italic_ word and a `code block` and an ![obi wan image](https://i.imgur.com/fJRm4Vk.jpeg) and a [link](https://boot.dev)"
		matches = text_to_textnodes(text)
		self.assertListEqual([
    TextNode("This is ", TextType.PLAIN),
    TextNode("text", TextType.BOLD),
    TextNode(" with an ", TextType.PLAIN),
    TextNode("italic", TextType.ITALIC),
    TextNode(" word and a ", TextType.PLAIN),
    TextNode("code block", TextType.CODE),
    TextNode(" and an ", TextType.PLAIN),
    TextNode("obi wan image", TextType.IMAGE, "https://i.imgur.com/fJRm4Vk.jpeg"),
    TextNode(" and a ", TextType.PLAIN),
    TextNode("link", TextType.LINK, "https://boot.dev"),
], matches)

	def test_markdown_to_blocks(self):
		md = """ 
This is **bolded** paragraph

This is another paragraph with _italic_ text and `code` here
This is the same paragraph on a new line

- This is a list
- with items
"""
		blocks = markdown_to_blocks(md)
		self.assertEqual(blocks, ["This is **bolded** paragraph", "This is another paragraph with _italic_ text and `code` here\nThis is the same paragraph on a new line", "- This is a list\n- with items"])

	def test_block_to_block_type_paragraph(self):
		md = """
This is testing for block_type.paragraph
"""
		blocks = markdown_to_blocks(md)
		temp = block_to_block_type(blocks[0])
		self.assertEqual(temp, BlockType.PARAGRAPH)

	def test_block_to_block_type_headings(self):
		md = """
### This is a heading
"""
		blocks = markdown_to_blocks(md)
		temp = block_to_block_type(blocks[0])
		self.assertEqual(temp, BlockType.HEADING)

	def test_block_to_block_type_headings2(self):
		md = """
########### This is not a heading
"""
		blocks = markdown_to_blocks(md)
		temp = block_to_block_type(blocks[0])
		self.assertNotEqual(temp, BlockType.HEADING)

	def test_block_to_block_type_Code(self):
		md = """
```
This is a code block
```
"""
		blocks = markdown_to_blocks(md)
		temp = block_to_block_type(blocks[0])
		self.assertEqual(temp, BlockType.CODE)

	def test_block_to_block_type_code_2(self):
		md = """
```This is not code block```
"""
		blocks = markdown_to_blocks(md)
		temp = block_to_block_type(blocks[0])
		self.assertNotEqual(temp, BlockType.CODE)

	def test_block_to_block_type_code_3(self):
		md = """
`This is also not code block`
"""
		blocks = markdown_to_blocks(md)
		temp = block_to_block_type(blocks[0])
		self.assertNotEqual(temp, BlockType.CODE)

	def test_block_to_block_type_code_4(self):
		md = """
```
This is also also not code block
"""
		blocks = markdown_to_blocks(md)
		temp = block_to_block_type(blocks[0])
		self.assertNotEqual(temp, BlockType.CODE)

	def test_block_to_block_type_quote(self):
		md = """
> This is a quote, john
"""
		blocks = markdown_to_blocks(md)
		temp = block_to_block_type(blocks[0])
		self.assertEqual(temp, BlockType.QUOTE)

	def test_block_to_block_type_quote2(self):
		md = """
> This is a quote, John
This, however, is not a quote, John
> Please know the difference
"""
		blocks = markdown_to_blocks(md)
		temp = block_to_block_type(blocks[0])
		self.assertNotEqual(temp, BlockType.QUOTE)

	def test_block_to_block_type_quote3(self):
		md = """
> This 
> was
> almost 
> a
> quote
John
"""
		blocks = markdown_to_blocks(md)
		temp = block_to_block_type(blocks[0])
		self.assertNotEqual(temp, BlockType.QUOTE)

	def test_block_to_block_type_unordered(self):
		md = """
- This is an 
- ordered list
- actually, no, it's unordered
"""
		blocks = markdown_to_blocks(md)
		temp = block_to_block_type(blocks[0])
		self.assertEqual(temp, BlockType.UNORDERED_LIST)

	def test_block_to_block_type_unordered2(self):
		md = """
- This
isn't
- an ordered 
or unordered
- list
"""
		blocks = markdown_to_blocks(md)
		temp = block_to_block_type(blocks[0])
		self.assertNotEqual(temp, BlockType.UNORDERED_LIST)

	def test_block_to_block_type_ordered(self):
		md = """
1. This is an
2. ordered list
3. John
"""
		blocks = markdown_to_blocks(md)
		temp = block_to_block_type(blocks[0])
		self.assertEqual(temp, BlockType.ORDERED_LIST)

	def test_block_to_block_type_ordered2(self):
		md = """
1. This is
3. list
2. not an ordered
4. john
"""
		blocks = markdown_to_blocks(md)
		temp = block_to_block_type(blocks[0])
		self.assertNotEqual(temp, BlockType.ORDERED_LIST)

	def test_block_to_block_type_ordered3(self):
		md = """
1 This is
2 not an
3 ordered list
"""
		blocks = markdown_to_blocks(md)
		temp = block_to_block_type(blocks[0])
		self.assertNotEqual(temp, BlockType.ORDERED_LIST)

	def test_paragraphs(self):
		md = """
This is **bolded** paragraph
text in a p
tag here

This is another paragraph with _italic_ text and `code` here

"""

		node = markdown_to_html_node(md)
		html = node.to_html()
		self.assertEqual(html, "<div><p>This is <b>bolded</b> paragraph text in a p tag here</p><p>This is another paragraph with <i>italic</i> text and <code>code</code> here</p></div>")

	def test_codeblock(self):
		md = """
```
This is text that _should_ remain
the **same** even with inline stuff
```
"""

		node = markdown_to_html_node(md)
		html = node.to_html()
		self.assertEqual(html, "<div><pre><code>This is text that _should_ remain\nthe **same** even with inline stuff\n</code></pre></div>")

	def test_extract_title(self):
		md = """
# This is a heading with h1.
"""

		text = extract_title(md)
		self.assertEqual(text, "This is a heading with h1.")

	def test_extract_title2(self):
		md = """
### This is a heading with h3.
"""

		try:
			extract_title(md)
		except Exception as e:
			print(f"Caught expected error: {e}")


if __name__ == "__main__":
    unittest.main()
