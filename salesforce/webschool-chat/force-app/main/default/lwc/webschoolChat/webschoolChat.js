import { LightningElement, api } from 'lwc';
import send from '@salesforce/apex/WebschoolChatController.send';

const MAX_USER_MESSAGES = 20;

export default class WebschoolChat extends LightningElement {
    @api title = 'Une question ?';
    @api welcome = 'Bonjour ! Posez-moi vos questions sur WebSchool.';
    @api placeholder = 'Écrivez votre message…';
    @api sendLabel = 'Envoyer';

    messages = [];
    draft = '';
    loading = false;
    error = '';
    counter = 0;

    get userCount() {
        return this.messages.filter((m) => m.role === 'user').length;
    }
    get blocked() {
        return this.userCount >= MAX_USER_MESSAGES;
    }
    get sendDisabled() {
        return this.loading || this.blocked || !this.draft.trim();
    }

    handleInput(event) {
        this.draft = event.target.value;
    }

    async handleSubmit(event) {
        event.preventDefault();
        const text = this.draft.trim();
        if (!text || this.loading || this.blocked) {
            return;
        }
        this.error = '';
        this.draft = '';
        this.push('user', text);
        this.loading = true;
        try {
            const history = this.messages.map((m) => ({ role: m.role, text: m.text }));
            const answer = await send({ historyJson: JSON.stringify(history) });
            this.push('model', answer);
        } catch (e) {
            this.error = (e && e.body && e.body.message) || 'Le chat est indisponible pour le moment.';
        } finally {
            this.loading = false;
            this.scrollDown();
        }
    }

    push(role, text) {
        this.counter += 1;
        this.messages = [
            ...this.messages,
            { id: 'm' + this.counter, role, text, cls: 'bubble ' + role }
        ];
        this.scrollDown();
    }

    scrollDown() {
        // eslint-disable-next-line @lwc/lwc/no-async-operation
        setTimeout(() => {
            const log = this.refs.log;
            if (log) {
                log.scrollTop = log.scrollHeight;
            }
        }, 0);
    }
}
