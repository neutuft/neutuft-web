class DesignSimulator {
    constructor() {
        this.colors = [];
        this.templates = [];
        this.bindMethods();
    }

    bindMethods() {
        this.randomizeSelection = this.randomizeSelection.bind(this);
        this.updateSVG = this.updateSVG.bind(this);
        this.updateColors = this.updateColors.bind(this);
    }

    async init() {
        await this.loadData();
        this.createDesignGroup();
        this.createColorGroups();
        this.setInitialState();
        this.addEventListeners();
        this.initCopyButton();
    }

    async loadData() {
        try {
            const [colorsResponse, templatesResponse] = await Promise.all([
                fetch('assets/json/colors.json'),
                fetch('assets/json/templates.json')
            ]);
            
            const colorsData = await colorsResponse.json();
            const templatesData = await templatesResponse.json();
            
            this.colors = colorsData.colors;
            this.templates = templatesData.templates;
        } catch (error) {
            console.error('Failed to load data:', error);
        }
    }

    createDesignGroup() {
        const designGroup = document.getElementById("designGroup");
        this.templates.forEach((template, index) => {
            const input = document.createElement("input");
            input.type = "radio";
            input.name = "design";
            input.value = template[0];
            input.id = `design-${index + 1}`;

            const label = document.createElement("label");
            label.setAttribute("for", `design-${index + 1}`);
            label.innerHTML = template[1];

            designGroup.appendChild(input);
            designGroup.appendChild(label);
        });
    }

    createColorGroups() {
        ["colorGroup1", "colorGroup2", "colorGroup3"].forEach((groupId, groupIndex) => {
            const colorGroup = document.getElementById(groupId);
            this.colors.forEach((color, i) => {
                const [id, hex, available] = color;
                if (!available) return;

                const input = document.createElement("input");
                input.type = "radio";
                input.name = `color${groupIndex + 1}`;
                input.value = i;
                input.id = `color${groupIndex + 1}-${i + 1}`;

                const label = document.createElement("label");
                label.setAttribute("for", input.id);
                label.style.backgroundColor = hex;
                label.textContent = id;

                colorGroup.appendChild(input);
                colorGroup.appendChild(label);
            });
        });
    }

    setInitialState() {
        const defaultSelections = {
            design: '01',
            colors: ['01', '02', '19']
        };

        const urlParams = new URLSearchParams(window.location.search);
        if (urlParams.has('code')) {
            const code = urlParams.get('code');
            if (code.length === 8) {
                const [designIndex, ...colorIds] = code.split('');
                if (this.isValidCode(designIndex, ...colorIds)) {
                    document.querySelector(`input[name="design"][value="${designIndex}"]`).checked = true;
                    colorIds.forEach((colorId, i) => {
                        const colorIndex = this.colors.findIndex(color => color[0] === colorId);
                        if (colorIndex !== -1) {
                            document.getElementById(`color${i + 1}-${colorIndex + 1}`).checked = true;
                        }
                    });
                    this.updateSVG();
                    return;
                }
            }
        }
        document.querySelector(`input[name="design"][value="${defaultSelections.design}"]`).checked = true;
        defaultSelections.colors.forEach((colorId, i) => {
            const colorIndex = this.colors.findIndex(color => color[0] === colorId);
            if (colorIndex !== -1) {
                document.getElementById(`color${i + 1}-${colorIndex + 1}`).checked = true;
            }
        });
        this.updateSVG();
    }

    isValidCode(designIndex, ...colorIds) {
        const designNumber = parseInt(designIndex);
        return designNumber >= 1 && designNumber <= this.templates.length &&
            colorIds.every(id => this.colors.some(color => color[0] === id));
    }

    randomizeSelection() {
        const designs = document.querySelectorAll('input[name="design"]');
        const randomDesign = designs[Math.floor(Math.random() * designs.length)];
        randomDesign.checked = true;

        ['color1', 'color2', 'color3'].forEach(colorName => {
            const colors = Array.from(document.querySelectorAll(`input[name="${colorName}"]`))
                .filter(input => {
                    const label = document.querySelector(`label[for="${input.id}"]`);
                    return window.getComputedStyle(label).display !== 'none';
                });
            const randomColor = colors[Math.floor(Math.random() * colors.length)];
            randomColor.checked = true;
        });
        this.updateSVG();
    }

    addEventListeners() {
        document.getElementById("designGroup").addEventListener("change", this.updateSVG);
        ["colorGroup1", "colorGroup2", "colorGroup3"].forEach(groupId => {
            document.getElementById(groupId).addEventListener("change", this.updateColors);
        });
        document.getElementById('randomButton').addEventListener('click', this.randomizeSelection);
    }

    initCopyButton() {
        const copyButton = document.getElementById('copyButton');
        copyButton.addEventListener('click', () => {
            const codeDisplay = document.getElementById('codeDisplay');
            navigator.clipboard.writeText(codeDisplay.textContent)
                .then(() => {
                    copyButton.textContent = '✓';
                    setTimeout(() => {
                        copyButton.textContent = 'copy';
                    }, 2000);
                })
                .catch(err => {
                    console.error('Failed to copy:', err);
                });
        });
    }

    updateSVG() {
        const designInput = document.querySelector('input[name="design"]:checked');
        if (designInput) {
            const designIndex = parseInt(designInput.value) - 1;
            const previewContainer = document.getElementById("previewContainer");
            if (this.templates[designIndex]) {
                previewContainer.innerHTML = this.templates[designIndex][1];
                this.updateColors();
            } else {
                console.error(`No SVG template found for index ${designIndex}`);
            }
        }
    }

    updateAllSVGColors() {
        const colorClasses = ['color1', 'color2', 'color3'];
        const selectedColors = colorClasses.map((_, i) =>
            this.colors[document.querySelector(`input[name="color${i + 1}"]:checked`).value][1]
        );

        colorClasses.forEach((colorClass, i) => {
            const elements = document.querySelectorAll(`.${colorClass}`);
            elements.forEach(element => {
                element.setAttribute("fill", selectedColors[i]);
            });
        });
    }

    updateColors() {
        this.updateAllSVGColors();

        const designIndex = document.querySelector('input[name="design"]:checked').value;
        const colorIndices = [1, 2, 3].map(i => 
            document.querySelector(`input[name="color${i}"]:checked`).value
        );
        const code = designIndex + colorIndices.map(i => this.colors[i][0]).join('');
        document.getElementById("codeDisplay").textContent = code;
        this.updateURL(code);
    }

    updateURL(code) {
        const newURL = `${window.location.origin}${window.location.pathname}?code=${code}`;
        window.history.replaceState({}, '', newURL);
    }
}

document.addEventListener("DOMContentLoaded", () => {
    const simulator = new DesignSimulator();
    simulator.init();
});ï