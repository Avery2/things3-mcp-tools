-- Get all tags from Things3
-- Usage: osascript get_tags.applescript
-- Outputs one line per tag with tab-delimited fields

on run
	tell application "Things3"
		repeat with aTag in tags
			set tagId to id of aTag
			set tagName to name of aTag

			set parentTagName to ""
			try
				set parentTagObj to parent tag of aTag
				if parentTagObj is not missing value then
					set parentTagName to name of parentTagObj
				end if
			end try

			-- Output tab-delimited
			log tagId & tab & tagName & tab & parentTagName
		end repeat
	end tell
end run
