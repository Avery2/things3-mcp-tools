-- Get projects from Things3, optionally filtered by area
-- Usage: osascript get_projects.applescript [area_name]
-- Outputs one line per project with tab-delimited fields

on run argv
	set filterByArea to false
	set targetArea to ""

	if (count of argv) > 0 then
		set filterByArea to true
		set targetArea to item 1 of argv
	end if

	tell application "Things3"
		repeat with aProject in projects
			set shouldInclude to true

			-- Filter by area if specified
			if filterByArea then
				set projectArea to ""
				try
					set areaObj to area of aProject
					if areaObj is not missing value then
						set projectArea to name of areaObj
					end if
				end try

				if projectArea is not equal to targetArea then
					set shouldInclude to false
				end if
			end if

			if shouldInclude then
				set projectId to id of aProject
				set projectName to name of aProject
				set projectNotes to notes of aProject
				set projectStatus to status of aProject as text

				set projectArea to ""
				try
					set areaObj to area of aProject
					if areaObj is not missing value then
						set projectArea to name of areaObj
					end if
				end try

				set projectTags to tag names of aProject

				-- Output tab-delimited
				log projectId & tab & projectName & tab & projectNotes & tab & projectStatus & tab & projectArea & tab & projectTags
			end if
		end repeat
	end tell
end run
