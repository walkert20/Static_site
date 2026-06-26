import unittest
from htmlnode import HTMLNode, LeafNode, ParentNode
from textnode import *

class TestHtmlNode(unittest.TestCase):
	def test_props_to_html(self):
		node = HTMLNode("a", "This is the value", ["This is", "the list"], {"This is": "The prop"})
		temp = node.props_to_html()
		assert (temp == " This is=The prop")

	def test_props_to_html2(self):
		node = HTMLNode()
		temp = node.props_to_html()
		assert (temp == "")

	def test_props_to_html3(self):
		node = HTMLNode("b", "This is the value", [], {"A":"A letter", "3":"A number", "Fin":"end"})
		temp = node.props_to_html()
		assert (temp != "")
		assert (temp == " A=A letter 3=A number Fin=end")

	def test_to_html(self):
		node = HTMLNode("A", "This is the value", ["This is still", "a list"])
		try:
			node.to_html()
		except NotImplementedError as e:
			print(f"Caught expexcted error: {e}")

	def test_leaf_to_html(self):
		node = LeafNode("p", "Hello, world!")
		self.assertEqual(node.to_html(), "<p>Hello, world!</p>")

	def test_leaf_to_html2(self):
		node = LeafNode("a", "Click me!", {"href":"https://www.google.com"})
		self.assertEqual(node.to_html(), "<a href=https://www.google.com>Click me!</a>")

	def test_to_html_with_children(self):
		child_node = LeafNode("span", "child")
		parent_node = ParentNode("div", [child_node])
		self.assertEqual(parent_node.to_html(), "<div><span>child</span></div>")

	def test_to_html_with_grandchildren(self):
		grandchild_node = LeafNode("b", "grandchild")
		child_node = ParentNode("span", [grandchild_node])
		parent_node = ParentNode("div", [child_node])
		self.assertEqual(parent_node.to_html(), "<div><span><b>grandchild</b></span></div>",)

	def test_to_html_with_multiple_children(self):
		child_1 = LeafNode("span", "child 1")
		child_2 = LeafNode("span", "child 2")
		child_3 = LeafNode("span", "child 3")
		parent = ParentNode("div", [child_1, child_2, child_3])
		self.assertEqual(parent.to_html(), "<div><span>child 1</span><span>child 2</span><span>child 3</span></div>")

	def test_text(self):
		node = TextNode("This is a text node", TextType.PLAIN)
		html_node = text_node_to_html_node(node)
		self.assertEqual(html_node.tag, None)
		self.assertEqual(html_node.value, "This is a text node")

if __name__ == "__main__":
	unittest.main()
