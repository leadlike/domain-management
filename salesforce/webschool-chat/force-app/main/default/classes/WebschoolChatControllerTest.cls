@IsTest
private class WebschoolChatControllerTest {

    private class GeminiMock implements HttpCalloutMock {
        private Integer code;
        private String body;
        GeminiMock(Integer code, String body) { this.code = code; this.body = body; }
        public HttpResponse respond(HttpRequest req) {
            HttpResponse res = new HttpResponse();
            res.setStatusCode(code);
            res.setBody(body);
            return res;
        }
    }

    private static final String OK_BODY =
        '{"candidates":[{"content":{"parts":[{"text":"Bonjour !"}]}}]}';

    @IsTest
    static void sendReturnsAnswerAndCountsUsage() {
        Test.setMock(HttpCalloutMock.class, new GeminiMock(200, OK_BODY));
        Test.startTest();
        String a = WebschoolChatController.send('[{"role":"user","text":"Salut"}]');
        String b = WebschoolChatController.send('[{"role":"user","text":"Encore"}]');
        Test.stopTest();
        System.assertEquals('Bonjour !', a);
        System.assertEquals('Bonjour !', b);
        List<Gemini_Chat_Usage__c> u = [SELECT Count__c FROM Gemini_Chat_Usage__c];
        System.assertEquals(1, u.size());
        System.assertEquals(2, u[0].Count__c);
    }

    @IsTest
    static void httpErrorGivesFriendlyMessage() {
        Test.setMock(HttpCalloutMock.class, new GeminiMock(500, '{}'));
        try {
            WebschoolChatController.send('[{"role":"user","text":"Salut"}]');
            System.assert(false, 'exception attendue');
        } catch (AuraHandledException e) {
            System.assert(e.getMessage().contains('indisponible'));
        }
    }

    @IsTest
    static void rejectsBadInput() {
        for (String bad : new List<String>{ 'xx', '[]', '[{"role":"system","text":"a"}]', '[{"role":"model","text":"a"}]', '[{"role":"user","text":" "}]' }) {
            try {
                WebschoolChatController.send(bad);
                System.assert(false, 'exception attendue pour ' + bad);
            } catch (AuraHandledException e) {
                System.assert(String.isNotBlank(e.getMessage()));
            }
        }
    }

    @IsTest
    static void truncatesLongTextAndHistory() {
        List<String> parts = new List<String>();
        for (Integer i = 0; i < 15; i++) {
            parts.add('{"role":"' + (Math.mod(i, 2) == 0 ? 'user' : 'model') + '","text":"' + 'x'.repeat(2000) + '"}');
        }
        // 15 items, last index 14 is "user"
        List<WebschoolChatController.ChatMessage> out = WebschoolChatController.parse('[' + String.join(parts, ',') + ']');
        System.assertEquals(WebschoolChatController.MAX_TURNS, out.size());
        System.assertEquals(WebschoolChatController.MAX_CHARS, out[0].text.length());
    }

    @IsTest
    static void hourlyCapBlocks() {
        insert new Gemini_Chat_Usage__c(Name = Datetime.now().formatGmt('yyyyMMddHH'), Count__c = WebschoolChatController.MAX_PER_HOUR);
        Test.setMock(HttpCalloutMock.class, new GeminiMock(200, OK_BODY));
        try {
            WebschoolChatController.send('[{"role":"user","text":"Salut"}]');
            System.assert(false, 'exception attendue');
        } catch (AuraHandledException e) {
            System.assert(e.getMessage().contains('sollicité'));
        }
    }

    @IsTest
    static void emptyAnswerIsAnError() {
        try {
            WebschoolChatController.extractText('{"candidates":[]}');
            System.assert(false, 'exception attendue');
        } catch (AuraHandledException e) {
            System.assert(String.isNotBlank(e.getMessage()));
        }
    }
}
