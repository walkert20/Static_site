class HTMLNode:
	def __init__(self, tag=None, value=None, children=None, props=None):
		self.tag = tag
		self.value = value
		self.children = children
		self.props = props

	def to_html(self):
		raise NotImplementedError()

	def props_to_html(self):
		temp = ""
		if self.props == None:
			return ""
		for i in self.props:
			temp += f" {i}={self.props[i]}"
		return temp

	def __repr__(self):
		return f"Htmlnode: {self.tag}, {self.value}, {self.children}, {self.props}"

class LeafNode(HTMLNode):
	def __init__(self, tag, value, props=None):
		super().__init__(tag, value)
		self.props = props

	def to_html(self):
		if self.value == None:
			raise ValueError("No value detected.")
		if self.tag == None:
			return self.value
		if self.props != None:
			for i in self.props:
				return f"<{self.tag} {i}={self.props[i]}>{self.value}</{self.tag}>"
		return f"<{self.tag}>{self.value}</{self.tag}>"

	def __repr__(self):
		return f"LeafNode: {self.tag}, {self.value}, {self.props}"

class ParentNode(HTMLNode):
	def __init__(self, tag, children, props=None):
		super().__init__(tag, None, children)
		self.props = props

	def to_html(self):
		if self.tag == None:
			raise ValueError("No tag detected.")
		if self.children == None:
			raise ValueError("No children detected.")
		temp = f"<{self.tag}>"
		for i in self.children:
			temp += i.to_html()
		temp += f"</{self.tag}>"
		return temp
