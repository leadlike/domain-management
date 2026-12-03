# WebSchool chat (LWC + Gemini)

Public chat for the WebSchool Experience Cloud site (guest users, no licence). An LWC calls an Apex class, which calls the Gemini API through a Named Credential. The API key is entered by Maxime in Setup only; it is never in code or in Git.

Scope: simple Gemini Q&A. No Salesforce data is read. Only a counter (`Gemini_Chat_Usage__c`) is written: max 300 messages per hour for the whole site, 20 messages per visitor session, 1000 characters per message, last 10 turns sent to Gemini.

## Content
- `WebschoolChatController` (Apex, without sharing, model constant `MODEL`) + tests
- `webschoolChat` (LWC, exposed to Experience Builder)
- `Gemini_Chat_Usage__c` (counter object)

## Setup (once)
1. Create a Gemini API key in Google AI Studio (aistudio.google.com/apikey). Set a spending limit on the project.
2. Setup > Named Credentials > External Credentials > New: label and name `Gemini_Key`, protocol Custom. Add principal `GeminiPrincipal` (Named Principal) with one authentication parameter `ApiKey` = the key (paste it yourself).
3. Setup > Named Credentials > New: name `Gemini_API`, URL `https://generativelanguage.googleapis.com`, external credential `Gemini_Key`, uncheck "Generate Authorization Header", add custom header `x-goog-api-key` with value `{!$Credential.Gemini_Key.ApiKey}`.
4. Deploy: `sf project deploy start --source-dir force-app --test-level RunLocalTests` (from this folder).
5. Guest profile of the site: enable Apex class `WebschoolChatController` and external credential principal access `Gemini_Key - GeminiPrincipal`.
6. Experience Builder: drag "WebSchool Chat" on the page, publish.

## Change the model
Edit `MODEL` in `WebschoolChatController.cls` (Google retires Flash models regularly; check the Gemini API changelog) and redeploy.
