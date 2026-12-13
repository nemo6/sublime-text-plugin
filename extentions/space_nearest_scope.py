class SpaceNearestScopeCommand(sublime_plugin.TextCommand):
	def run(self, edit):
		for selection in self.view.sel():
			pos = selection.begin()
			print( { "pos" : pos } )

			line_selection = self.view.line( pos )
			start_line = line_selection.begin()
			end_line   = line_selection.end() 

			pool = []
			for opener, closer in [ ("[", "]") , ("{", "}") , ("(", ")") ]:
				left = self._find_left( self , pos, opener, start_line, end_line )
				right = self._find_right( self , pos, closer, start_line, end_line )
				if left is not None and right is not None :
					pool.append( [left,right] )

			if len( pool ) == 0:
				return

			best = min( pool, key=lambda r: abs( ( ( r[0] + r[1] ) / 2 ) - pos ))

			a,b = best
			bool_a = self._ensure_space_after_open( edit , a )
			bool_b = self._ensure_space_before_close( edit , b )

			if bool_b:
				self.view.insert(edit, b , " ")

			if bool_a:
				self.view.insert(edit, a+1 , " ")

	def _find_left(self, local_self, pos, ch, min_pt, max_pt):
		i = min( pos , max_pt )
		while i >= min_pt:
			if self._is_code( local_self.view , i) and local_self.view.substr(i) == ch:
				return i
			i -= 1
		return None

	def _find_right(self, local_self, pos, ch, min_pt, max_pt):
		i = max( pos, min_pt )
		while i <= max_pt:
			if self._is_code( local_self.view, i) and local_self.view.substr(i) == ch:
				return i
			i += 1
		return None

	def _ensure_space_after_open(self, edit, pt):
		return ( pt + 1 >= self.view.size() or self.view.substr(pt + 1) != " " )

	def _ensure_space_before_close(self, edit, pt):
		return ( pt <= 0 or self.view.substr( pt - 1 ) != " " )

	def _is_code(self, view, pt):
		scope = view.scope_name(pt)
		ignored = ( "string", "comment", "regex", "regexp" )
		return not any(x in scope for x in ignored)
