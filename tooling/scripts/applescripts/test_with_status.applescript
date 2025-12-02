-- Test with status field
on run argv
    set listName to item 1 of argv

    tell application "Things3"
        set taskList to to dos of list listName

        set output to "["
        set itemCount to 0

        repeat with aTodo in taskList
            if itemCount > 0 then
                set output to output & ","
            end if

            set taskId to id of aTodo
            set taskTitle to name of aTodo

            -- Handle status - just convert to string
            set taskStatus to ""
            try
                set statusValue to status of aTodo
                -- Convert the enum to string by coercion
                set taskStatus to statusValue as string
            on error
                set taskStatus to "unknown"
            end try

            set output to output & "{"
            set output to output & "\"uuid\":\"" & taskId & "\","
            set output to output & "\"title\":\"" & taskTitle & "\","
            set output to output & "\"status\":\"" & taskStatus & "\""
            set output to output & "}"

            set itemCount to itemCount + 1

            if itemCount >= 5 then
                exit repeat
            end if
        end repeat

        set output to output & "]"
        return output
    end tell
end run
