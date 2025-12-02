-- Get all areas from Things3
-- Usage: osascript get_areas.applescript
-- Outputs one line per area with tab-delimited fields

on run
	tell application "Things3"
		repeat with anArea in areas
			set areaId to id of anArea
			set areaName to name of anArea
			set areaTags to tag names of anArea

			-- Output tab-delimited
			log areaId & tab & areaName & tab & areaTags
		end repeat
	end tell
end run
