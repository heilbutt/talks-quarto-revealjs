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
            // a slide with a background colour of its own passes it on to the bar
            const colour = slide.getAttribute('data-background-color');
            const background = deck.getSlideBackground(slide);
            const light = [slide, background].some((element) => element && element.classList.contains('has-light-background'));
            footer.style.background = colour || '';
            footer.classList.toggle('on-light', Boolean(colour) && light);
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

        // reveal sizes stretched images when it lays out the slides, but loads images only near
        // the current slide: one that arrives after a jump would keep the height 0 of that layout
        deck.getSlidesElement().addEventListener('load', (event) => {
            if (event.target.matches('img.r-stretch, img.stretch')) deck.layout();
        }, true);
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
