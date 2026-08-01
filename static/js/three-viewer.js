/**
 * Three.js 3D Product Viewer
 * Renders an interactive 3D representation of clothing products.
 * Supports rotation (drag) and zoom (scroll).
 */
(function () {
    const container = document.getElementById('viewer3d');
    const canvas = document.getElementById('threeCanvas');
    if (!container || !canvas || typeof THREE === 'undefined') return;

    // Scene setup
    const scene = new THREE.Scene();
    scene.background = new THREE.Color(0x1a1a24);

    const width = container.clientWidth;
    const height = container.clientHeight;

    const camera = new THREE.PerspectiveCamera(45, width / height, 0.1, 1000);
    camera.position.set(0, 0, 5);

    const renderer = new THREE.WebGLRenderer({ canvas, antialias: true });
    renderer.setSize(width, height);
    renderer.setPixelRatio(window.devicePixelRatio);

    // Lighting
    const ambientLight = new THREE.AmbientLight(0x7c3aed, 0.4);
    scene.add(ambientLight);

    const directionalLight = new THREE.DirectionalLight(0xffffff, 0.8);
    directionalLight.position.set(5, 5, 5);
    scene.add(directionalLight);

    const pointLight1 = new THREE.PointLight(0x06b6d4, 0.6, 50);
    pointLight1.position.set(-3, 3, 3);
    scene.add(pointLight1);

    const pointLight2 = new THREE.PointLight(0x7c3aed, 0.4, 50);
    pointLight2.position.set(3, -2, 2);
    scene.add(pointLight2);

    // Create clothing-like 3D geometry
    const group = new THREE.Group();

    // Main body (torso/shirt shape)
    const bodyGeometry = new THREE.CylinderGeometry(0.8, 0.9, 2.0, 32, 1, true);
    const bodyMaterial = new THREE.MeshPhysicalMaterial({
        color: 0x7c3aed,
        metalness: 0.1,
        roughness: 0.6,
        transparent: true,
        opacity: 0.9,
        side: THREE.DoubleSide,
    });
    const body = new THREE.Mesh(bodyGeometry, bodyMaterial);
    group.add(body);

    // Collar
    const collarGeometry = new THREE.TorusGeometry(0.5, 0.08, 16, 32);
    const collarMaterial = new THREE.MeshPhysicalMaterial({
        color: 0xa78bfa,
        metalness: 0.2,
        roughness: 0.4,
    });
    const collar = new THREE.Mesh(collarGeometry, collarMaterial);
    collar.position.y = 1.0;
    collar.rotation.x = Math.PI / 2;
    group.add(collar);

    // Sleeves
    const sleeveGeometry = new THREE.CylinderGeometry(0.25, 0.3, 1.0, 16);
    const sleeveMaterial = new THREE.MeshPhysicalMaterial({
        color: 0x7c3aed,
        metalness: 0.1,
        roughness: 0.6,
        transparent: true,
        opacity: 0.85,
    });

    const leftSleeve = new THREE.Mesh(sleeveGeometry, sleeveMaterial);
    leftSleeve.position.set(-1.1, 0.3, 0);
    leftSleeve.rotation.z = Math.PI / 4;
    group.add(leftSleeve);

    const rightSleeve = new THREE.Mesh(sleeveGeometry, sleeveMaterial);
    rightSleeve.position.set(1.1, 0.3, 0);
    rightSleeve.rotation.z = -Math.PI / 4;
    group.add(rightSleeve);

    // Hanger
    const hangerCurve = new THREE.TorusGeometry(0.35, 0.025, 8, 32, Math.PI);
    const hangerMaterial = new THREE.MeshStandardMaterial({ color: 0x94a3b8 });
    const hanger = new THREE.Mesh(hangerCurve, hangerMaterial);
    hanger.position.y = 1.5;
    hanger.rotation.x = Math.PI;
    group.add(hanger);

    const hangerHook = new THREE.CylinderGeometry(0.015, 0.015, 0.3, 8);
    const hook = new THREE.Mesh(hangerHook, hangerMaterial);
    hook.position.y = 1.8;
    group.add(hook);

    // Floating particles
    const particleCount = 60;
    const particleGeometry = new THREE.BufferGeometry();
    const positions = new Float32Array(particleCount * 3);
    for (let i = 0; i < particleCount; i++) {
        positions[i * 3] = (Math.random() - 0.5) * 8;
        positions[i * 3 + 1] = (Math.random() - 0.5) * 8;
        positions[i * 3 + 2] = (Math.random() - 0.5) * 8;
    }
    particleGeometry.setAttribute('position', new THREE.BufferAttribute(positions, 3));
    const particleMaterial = new THREE.PointsMaterial({
        color: 0x7c3aed,
        size: 0.03,
        transparent: true,
        opacity: 0.5,
    });
    const particles = new THREE.Points(particleGeometry, particleMaterial);
    scene.add(particles);

    scene.add(group);

    // Drag rotation controls
    let isDragging = false;
    let previousMouse = { x: 0, y: 0 };
    let rotationSpeed = { x: 0, y: 0 };

    canvas.addEventListener('mousedown', (e) => {
        isDragging = true;
        previousMouse = { x: e.clientX, y: e.clientY };
    });

    canvas.addEventListener('mousemove', (e) => {
        if (!isDragging) return;
        const deltaX = e.clientX - previousMouse.x;
        const deltaY = e.clientY - previousMouse.y;
        rotationSpeed.x = deltaY * 0.005;
        rotationSpeed.y = deltaX * 0.005;
        group.rotation.x += rotationSpeed.x;
        group.rotation.y += rotationSpeed.y;
        previousMouse = { x: e.clientX, y: e.clientY };
    });

    canvas.addEventListener('mouseup', () => { isDragging = false; });
    canvas.addEventListener('mouseleave', () => { isDragging = false; });

    // Touch support
    canvas.addEventListener('touchstart', (e) => {
        isDragging = true;
        previousMouse = { x: e.touches[0].clientX, y: e.touches[0].clientY };
    });

    canvas.addEventListener('touchmove', (e) => {
        if (!isDragging) return;
        e.preventDefault();
        const deltaX = e.touches[0].clientX - previousMouse.x;
        const deltaY = e.touches[0].clientY - previousMouse.y;
        group.rotation.x += deltaY * 0.005;
        group.rotation.y += deltaX * 0.005;
        previousMouse = { x: e.touches[0].clientX, y: e.touches[0].clientY };
    });

    canvas.addEventListener('touchend', () => { isDragging = false; });

    // Scroll zoom
    canvas.addEventListener('wheel', (e) => {
        e.preventDefault();
        camera.position.z += e.deltaY * 0.005;
        camera.position.z = Math.max(2, Math.min(10, camera.position.z));
    });

    // Animation loop
    function animate() {
        requestAnimationFrame(animate);

        // Auto-rotate when not dragging
        if (!isDragging) {
            group.rotation.y += 0.005;
            // Dampen rotation
            rotationSpeed.x *= 0.95;
            rotationSpeed.y *= 0.95;
        }

        // Float particles
        particles.rotation.y += 0.001;

        renderer.render(scene, camera);
    }

    animate();

    // Handle resize
    window.addEventListener('resize', () => {
        const w = container.clientWidth;
        const h = container.clientHeight;
        camera.aspect = w / h;
        camera.updateProjectionMatrix();
        renderer.setSize(w, h);
    });
})();
