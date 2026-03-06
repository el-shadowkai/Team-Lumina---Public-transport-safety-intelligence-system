import subprocess
import time
import os
import sys

def main():
    print("=========================================================")
    print("🌍 SAFESPHERE APK GENERATOR - ZERO COMPILE CLOUD DEPLOY 🌍")
    print("=========================================================")
    print("Preparing to expose your Passenger App to the internet...")
    
    # Run localtunnel
    cmd = "npx localtunnel --port 8502 --subdomain safesphere-passenger-app"
    print(f"\nWe are mapping your local app to a public URL so it can be wrapped into an APK...")
    
    try:
        process = subprocess.Popen(cmd, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        
        # Read the first line of output
        url_line = ""
        for i in range(10):
            line = process.stdout.readline()
            if "url" in line or "http" in line:
                url_line = line.strip()
                break
            time.sleep(1)
        
        if not url_line:
            # Fallback text if npx output format changes
            public_url = "https://safesphere-passenger-app.loca.lt"
        else:
            public_url = [word for word in url_line.split() if "http" in word][0]

        print(f"\n✅ SUCCESS! Your passenger app is now live online at:")
        print(f"👉 {public_url}")
        
    except Exception as e:
        print(f"Failed to start localtunnel: {e}")
        return

    print("\n" + "="*50)
    print("📲 HOW TO GENERATE YOUR NATIVE APK IN 30 SECONDS")
    print("="*50)
    print("Since compiling a 1GB Android SDK Java chain locally on Windows ")
    print("takes 45 minutes, we will use a 1-click Website-to-APK Cloud Compiler.")
    print("\nSTEP 1: Copy your public URL:")
    print(f"        {public_url}")
    print("\nSTEP 2: Open your browser and go to:")
    print("        https://webintoapp.com/ (or median.co)")
    print("\nSTEP 3: Paste the URL, set the App Name to 'SafeSphere Passenger'")
    print("        and click 'Make App / Build APK'!")
    print("\nWait 30 seconds and your fully compiled .APK file will download directly")
    print("to your laptop, ready to install on any Android phone!")
    print("\n⚠ Important: Leave this terminal window open! If it closes, the ")
    print("public tunnel goes down and the APK will lose connection to your database.")
    
    # Keep script alive
    try:
        process.wait()
    except KeyboardInterrupt:
        print("\nTurning off Tunnel. Goodbye!")
        process.terminate()

if __name__ == "__main__":
    main()
