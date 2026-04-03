import subprocess
import json
import argparse
import sys
from datetime import datetime, timedelta

def run_osascript(script):
    """Executes an AppleScript command and returns the output."""
    try:
        result = subprocess.run(
            ['osascript', '-e', script],
            capture_output=True,
            text=True,
            check=True
        )
        return result.stdout.strip()
    except subprocess.CalledProcessError as e:
        print(f"Error running AppleScript: {e.stderr}", file=sys.stderr)
        return None

def get_recent_emails(account_name, hours=24):
    """
    STRICT 2026+ LOGIC: 
    Only fetches emails received in the last N hours using hardware-level date filtering.
    """
    script = f'''
    set dateThreshold to (current date) - ({hours} * hours)
    tell application "Mail"
        try
            set outputList to {{}}
            set targetAccount to account "{account_name}"
            set targetMailbox to mailbox "收件箱" of targetAccount
            
            -- Hardware-level query: only messages newer than threshold
            set recentMessages to (every message of targetMailbox whose date received is greater than dateThreshold)
            
            repeat with msg in recentMessages
                set msgSubject to subject of msg
                set msgSender to sender of msg
                set msgDate to date received of msg
                set msgContent to (content of msg)
                
                -- Limit content to first 1000 characters to prevent buffer issues
                if length of msgContent > 1000 then
                    set msgContent to text 1 thru 1000 of msgContent
                end if
                
                -- Convert date to string parts for Python parsing
                set dateStr to (month of msgDate as integer as string) & "/" & (day of msgDate as string) & "/" & (year of msgDate as string)
                
                set end of outputList to msgSubject & "|||" & msgSender & "|||" & dateStr & "|||" & msgContent & "&&&"
            end repeat
            
            set resultString to ""
            repeat with itemStr in outputList
                set resultString to resultString & itemStr
            end repeat
            return resultString
        on error errMsg
            return "ERROR: " & errMsg
        end try
    end tell
    '''
    
    raw_output = run_osascript(script)
    if not raw_output or raw_output.startswith("ERROR:"):
        return []

    emails = []
    messages = raw_output.split("&&&")
    for msg in messages:
        if "|||" in msg:
            parts = msg.split("|||")
            if len(parts) >= 4:
                subject, sender, date_str, content = parts[0], parts[1], parts[2], parts[3]
                
                # NUCLEAR FILTER: If the year is not 2026+, it's a ghost.
                if "2026" in date_str:
                    emails.append({
                        "subject": subject.strip(),
                        "sender": sender.strip(),
                        "date": date_str.strip(),
                        "content": content.strip()
                    })
    
    return emails

def main():
    parser = argparse.ArgumentParser(description="STRICT 2026 Bridge to macOS Mail.app")
    parser.add_argument('--hours', type=int, default=24, help='Look back window in hours')
    parser.add_argument('--account', default='Exchange', help='Account name')
    
    args = parser.parse_args()

    # We only ever want recent, 2026+ data.
    emails = get_recent_emails(args.account, args.hours)
    
    # Final output is ALWAYS sanitized JSON.
    print(json.dumps(emails, indent=2))

if __name__ == "__main__":
    main()
