// Places the footer bar built by talk.lua (logo | author | event | date | slide number).
//
// On screen there is one footer, attached to the scaled slide area, that follows the
// current slide. In the print view (?print-pdf) every page gets its own copy.
(function () {
    function setup(deck) {
        const template = document.getElementById('talk-footer');
        if (!template) return;
        const slides = deck.getSlides();
        
        function configure(footer, slide) {
            const background = deck.getSlideBackground(slide);
            const has = (name) => slide.classList.contains(name) || (background && background.classList.contains(name));
            footer.classList.toggle('on-dark', has('has-dark-background'));
            footer.classList.toggle('on-light', has('has-light-background'));
            footer.hidden = slide.getAttribute('data-footer') === 'false';
            footer.querySelector('.talk-footer-number').textContent = slides.indexOf(slide) + 1;
        }
        
        function create() {
            return template.content.firstElementChild.cloneNode(true);
        }
        
        if (deck.isPrintView()) {
            const paginate = () => {
                slides.forEach((slide) => {
                    const page = slide.closest('.pdf-page');
                    if (!page || page.querySelector(':scope > .talk-footer')) return;
                    const footer = create();
                    configure(footer, slide);
                    page.appendChild(footer);
                });
            };
            if (document.querySelector('.reveal .slides .pdf-page')) paginate();
            else deck.on('pdf-ready', paginate);
            return;
        }
        
        const footer = create();
        deck.getSlidesElement().appendChild(footer);
        const update = () => {
            const slide = deck.getCurrentSlide();
            if (slide) configure(footer, slide);
        };
        deck.on('slidechanged', update);
        update();
    }
    
    function start() {
        const deck = window.Reveal;
        if (!deck) return;
        if (deck.isReady()) setup(deck);
        else deck.on('ready', () => setup(deck));
    }
    
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start);
    else start();
})();
