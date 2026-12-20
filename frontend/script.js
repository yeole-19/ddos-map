const myGlobe = Globe()(document.getElementById('globeViz'))
                .globeImageUrl('https://cdn.jsdelivr.net/npm/three-globe/example/img/earth-night.jpg')
                .backgroundImageUrl('https://cdn.jsdelivr.net/npm/three-globe/example/img/night-sky.png');

async function loadAttacks() {
    const url = "http://127.0.0.1:8000/attacks?limit=500";
    try {
        const response = await fetch(url);
        if (!response.ok) {
            throw new Error(`Response Status: ${response.status}`);
        }

        const result = await response.json();
        myGlobe.pointsData(result)
            .pointLat('latitude')
            .pointLng('longitude')
            .pointColor(d => {
                if (d.is_anomaly === -1){
                    return '#c084fc'
                }
                else if (d.abuse_score >= 90) {
                    return '#ff2e2e'
                }
                else if(d.abuse_score >= 70) {
                    return '#ff8c1a'
                }
                else {
                    return '#ffd633'
                }
            })
            .pointAltitude(d => {
                if (d.is_anomaly === -1) {
                    return (0.15)
                }
                return (0.02 + (d.abuse_score / 100) * 0.08)
            })
            .pointRadius(0.25)
            .pointLabel(d => `${d.is_anomaly === -1 ? '<b style="color:#c084fc;">⚠ ML Anomaly</b><br/>' : ''}<b>${d.ip_address}</b><br/>${d.city}, ${d.country_code}<br/>Score: ${d.abuse_score}`)        
        const arcs = result.slice(0, 30).map(d => ({
            startLat: d.latitude,
            startLng: d.longitude,
            endLat: 19.0760,
            endLng: 72.8777,
            color: ['#ff2e2e', '#ff8c1a']
        }));
        myGlobe.arcsData(arcs)
            .arcColor('color')
            .arcDashLength(0.4)
            .arcDashGap(0.2)
            .arcDashAnimateTime(2000)
            .arcStroke(0.5)
        console.log(result);
    } catch (error) {
        console.error(error.message);
    }
}

async function loadTrends() {
    const url = "http://127.0.0.1:8000/trends";
    try {
        const response = await fetch(url);
        if(!response.ok) {
            throw new Error(`Response Status: ${response.status}`);
        }

        const result = await response.json();
        result.forEach(item => {
            const li = document.createElement('li');
            li.textContent = `#${item.rank} ${item.country_name} - ${item.attack_share.toFixed(1)}%`;
            document.getElementById('trendsList').appendChild(li);
        });
    } catch (error) {
        console.error(error.message);
    }
}

loadAttacks()
loadTrends()